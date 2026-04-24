import os
import json
import asyncio
import httpx
from config.settings import settings
from config.logger import logger
from typing import Dict, Any, Optional

GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest",
]
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def _get_api_key() -> Optional[str]:
    key = getattr(settings, 'GEMINI_API_KEY', None) or os.getenv('GEMINI_API_KEY', '')
    if not key:
        return None
    key = str(key).strip().strip('"').strip("'")
    if key.lower() in ('mock', 'none', 'null', ''):
        return None
    return key


def _build_prompt(resume_text: str, analysis: Dict[str, Any]) -> str:
    score          = analysis.get('match_score', 'N/A')
    ats_score      = analysis.get('ats_score', 'N/A')
    semantic_score = analysis.get('semantic_score', 'N/A')
    found_skills   = analysis.get('extracted_skills', [])
    missing_skills = analysis.get('missing_skills', [])
    suggestions    = analysis.get('suggestions', [])
    job_level      = analysis.get('job_level', 'not specified')
    mode           = analysis.get('mode', 'normal')
    domains        = analysis.get('domains', [])
    sub_types      = analysis.get('sub_types', [])
    goals          = analysis.get('goals', [])
    jd_text        = analysis.get('job_description')

    role_context = f"Job Level: {job_level}"
    if domains:
        role_context += f"\nTarget Domain(s): {', '.join(domains)}"
    if sub_types:
        role_context += f"\nPreferred Work Type: {', '.join(sub_types)}"
    if goals:
        role_context += f"\nUser's Focus Areas: {', '.join(goals)}"
    if jd_text:
        role_context += f"\nTarget Job Description (JD): {jd_text[:1200]}"

    return f"""You are a world-class career coach specializing in the Indian job market.
Analyze this resume STRICTLY for the role context below and provide hyper-specific, actionable guidance.

ROLE CONTEXT:
{role_context}
Analysis Mode: {mode}

RESUME TEXT (first 3000 chars):
{resume_text[:3000]}

ANALYSIS SCORES:
- Overall Match Score: {score}%
- ATS Compatibility:   {ats_score}%
- Semantic Relevance:  {semantic_score}%

SKILLS FOUND ({len(found_skills)}): {', '.join(found_skills[:20])}
MISSING SKILLS ({len(missing_skills)}): {', '.join(missing_skills[:15])}
CURRENT SUGGESTIONS: {'; '.join(suggestions[:5])}

CRITICAL INSTRUCTIONS:
1. Tailor ALL advice specifically for a "{job_level}" role in "{', '.join(domains) if domains else 'general'}" domain.
2. For internship/fresher: focus on projects, academics, certifications, learning path.
3. For senior/manager: focus on leadership impact, metrics, and strategic value.
4. Reply with ONLY a valid JSON object. NO markdown, NO code fences, NO preamble text.

Return EXACTLY this JSON structure:
{{
  "ai_summary": "2-3 sentence executive assessment tailored to the {job_level} role and market positioning.",
  "strength_analysis": [
    "Strength 1 specific to {job_level} role expectations",
    "Strength 2 referencing actual skills from resume",
    "Strength 3 competitive advantage for this level"
  ],
  "improvement_plan": [
    "Specific action 1 with expected impact for {job_level} applications",
    "Specific action 2 measurable and clear",
    "Specific action 3 most critical for {job_level} level"
  ],
  "rewrite_suggestions": [
    "Before: [weak phrase from resume] → After: [stronger version with metrics/impact]",
    "Before: [another weak phrase] → After: [improved version]"
  ],
  "interview_tips": [
    "Interview tip specific to {job_level} role",
    "How to address skill gaps confidently",
    "Key talking points for {', '.join(domains) if domains else 'this domain'}"
  ],
  "skill_roadmap": [
    "Next 30 days: [specific skill or certification for {job_level} level]",
    "Next 60 days: [project or portfolio item to build]",
    "Next 90 days: [career milestone to target]"
  ],
  "overall_verdict": "Comprehensive 2-3 sentence verdict on readiness for {job_level} role market.",
  "hiring_probability": "Estimated selection probability for {job_level} roles with specific reasoning."
}}"""


async def _call_gemini(api_key: str, model: str, payload: dict, attempt: int = 1) -> dict:
    url = f"{GEMINI_BASE}/{model}:generateContent?key={api_key}"
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=payload, headers={'Content-Type': 'application/json'})

        if response.status_code == 429:
            retry_after = 25
            try:
                for detail in response.json().get('error', {}).get('details', []):
                    if 'retryDelay' in detail:
                        retry_after = int(float(detail['retryDelay'].replace('s', ''))) + 5
                        break
            except Exception:
                pass
            if attempt <= 2:
                logger.warning(f"Rate limited on {model} (attempt {attempt}). Retry in {retry_after}s...")
                await asyncio.sleep(retry_after)
                return await _call_gemini(api_key, model, payload, attempt + 1)
            else:
                response.raise_for_status()

        response.raise_for_status()
        return response.json()


def _extract_text_from_response(result: dict) -> Optional[str]:
    try:
        return result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text')
    except (IndexError, KeyError, TypeError):
        return None


def _parse_feedback(output_text: str) -> Dict[str, Any]:
    default = {
        'ai_summary': '',
        'strength_analysis': [],
        'improvement_plan': [],
        'rewrite_suggestions': [],
        'interview_tips': [],
        'skill_roadmap': [],
        'overall_verdict': '',
        'hiring_probability': '',
        'raw_text': output_text,
    }

    cleaned = output_text.strip()

    # Strip code fences if present
    for fence in ['```json', '```JSON', '```']:
        if cleaned.startswith(fence):
            cleaned = cleaned[len(fence):]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            break

    # Attempt 1: Direct JSON parse
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            for key in default:
                if key in parsed and key != 'raw_text':
                    default[key] = parsed[key]
            logger.info("Gemini: direct JSON parse succeeded")
            return default
    except json.JSONDecodeError:
        pass

    # Attempt 2: Find JSON object in text
    first_brace = cleaned.find('{')
    if first_brace != -1:
        depth, json_str = 0, None
        for i in range(first_brace, len(cleaned)):
            if cleaned[i] == '{':
                depth += 1
            elif cleaned[i] == '}':
                depth -= 1
                if depth == 0:
                    json_str = cleaned[first_brace:i + 1]
                    break
        if json_str:
            try:
                parsed = json.loads(json_str)
                if isinstance(parsed, dict):
                    for key in default:
                        if key in parsed and key != 'raw_text':
                            default[key] = parsed[key]
                    logger.info("Gemini: extracted JSON from text succeeded")
                    return default
            except json.JSONDecodeError as e:
                logger.warning(f"Gemini: JSON extraction failed: {e}")

    # Attempt 3: Section-based fallback
    logger.warning("Gemini: falling back to section text extraction")
    section_map = {
        'ai_summary': ['ai_summary', 'executive summary', 'summary'],
        'strength_analysis': ['strength', 'strengths', 'advantages'],
        'improvement_plan': ['improvement', 'action plan', 'areas for improvement'],
        'rewrite_suggestions': ['rewrite', 'content refinement', 'rephrase'],
        'interview_tips': ['interview', 'interview tips', 'preparation'],
        'skill_roadmap': ['roadmap', 'skill progression', 'next 30'],
        'overall_verdict': ['verdict', 'overall', 'conclusion'],
        'hiring_probability': ['hiring probability', 'probability', 'selection'],
    }
    current_section = None
    for line in output_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        clean = stripped.lstrip('#*•→►-').strip().rstrip(':').strip()
        lower = clean.lower()
        found = None
        for sec, keywords in section_map.items():
            if any(kw in lower for kw in keywords) and len(clean) < 70:
                found = sec
                break
        if found:
            current_section = found
            if ':' in stripped:
                content = stripped.split(':', 1)[1].strip().strip('*').strip()
                if content and len(content) > 10:
                    if isinstance(default[current_section], list):
                        default[current_section].append(content)
                    else:
                        default[current_section] = content
            continue
        if current_section and stripped:
            content = stripped.lstrip('-•*▸►→·0123456789.').strip()
            if content and len(content) > 5:
                if isinstance(default[current_section], list):
                    default[current_section].append(content)
                elif isinstance(default[current_section], str):
                    default[current_section] += (' ' + content if default[current_section] else content)
    return default


def _get_mock_feedback(job_level: str = '') -> Dict[str, Any]:
    level = job_level or 'mid-level'
    return {
        'ai_summary': f'Based on deep analysis, this {level} candidate shows strong foundational capabilities. The profile needs strategic keyword alignment and quantified achievements for maximum ATS pass-through.',
        'strength_analysis': [
            'Clear progression of responsibilities across roles — signals growth mindset.',
            'Technical skill groupings are logically structured and ATS-scannable.',
            'Good use of action verbs in recent experience blocks.',
        ],
        'improvement_plan': [
            'Quantify every achievement: "improved performance" → "improved performance by 35% in 6 months".',
            f'Add {"project descriptions" if level in ("internship","fresher") else "leadership impact statements"} to strengthen the profile.',
            'Integrate missing required skills naturally into project descriptions.',
        ],
        'rewrite_suggestions': [
            'Before: "Responsible for managing team" → After: "Led cross-functional team of 5, delivering 3 projects 20% under budget."',
            'Before: "Worked on various projects" → After: "Led 3 high-impact initiatives reducing processing time by 40%."',
        ],
        'interview_tips': [
            f'Prepare STAR-method responses tailored to {level} expectations.',
            'Explain the business value of your technical decisions, not just the implementation.',
            'Address skill gaps proactively — frame as "currently upskilling via X certification".',
        ],
        'skill_roadmap': [
            'Next 30 days: Obtain one relevant certification (AWS/Google/domain-specific).',
            'Next 60 days: Build a portfolio project demonstrating the key missing skill.',
            f'Next 90 days: Apply to 10+ targeted {level} roles with the updated resume.',
        ],
        'overall_verdict': f'Strong {level} candidate with ~75% structural match. With quantified metrics and keyword additions, this resume will confidently pass standard ATS filters.',
        'hiring_probability': f'High (70-80%) for core {level} roles. Moderate (50-60%) for more senior positions pending skill gap closure.',
        'raw_text': 'MOCK_DATA — GEMINI_API_KEY not set in backend/.env',
    }


async def generate_ai_feedback(resume_text: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
    api_key = _get_api_key()
    job_level = analysis.get('job_level', '')

    if not api_key:
        logger.warning('GEMINI_API_KEY missing — returning mock feedback.')
        return _get_mock_feedback(job_level)

    prompt = _build_prompt(resume_text, analysis)
    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'temperature': 0.65,
            'maxOutputTokens': 1400,
            'topP': 0.92,
            'topK': 40,
        },
        'safetySettings': [
            {'category': 'HARM_CATEGORY_HARASSMENT',        'threshold': 'BLOCK_ONLY_HIGH'},
            {'category': 'HARM_CATEGORY_HATE_SPEECH',       'threshold': 'BLOCK_ONLY_HIGH'},
            {'category': 'HARM_CATEGORY_SEXUALLY_EXPLICIT', 'threshold': 'BLOCK_ONLY_HIGH'},
            {'category': 'HARM_CATEGORY_DANGEROUS_CONTENT', 'threshold': 'BLOCK_ONLY_HIGH'},
        ],
    }

    last_error = None
    for model in GEMINI_MODELS:
        try:
            logger.info(f"Gemini: trying model {model}")
            result = await _call_gemini(api_key, model, payload)
            output_text = _extract_text_from_response(result)
            if not output_text:
                logger.warning(f"Gemini: {model} returned empty output, trying next...")
                continue
            logger.info(f"Gemini: success with {model} ({len(output_text)} chars)")
            return _parse_feedback(output_text)

        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            last_error = exc
            logger.warning(f"Gemini: {model} failed with HTTP {status}")
            if status in (401, 403):
                logger.error("Gemini: API key unauthorized.")
                return _get_mock_feedback(job_level)
            continue
        except httpx.TimeoutException:
            logger.warning(f"Gemini: {model} timed out")
            last_error = TimeoutError(f"{model} timed out")
            continue
        except Exception as exc:
            last_error = exc
            logger.warning(f"Gemini: {model} error: {exc}")
            continue

    logger.error(f"Gemini: all models failed. Returning mock. Last error: {last_error}")
    return _get_mock_feedback(job_level)


async def generate_resume_rewriter(resume_text: str, analysis: dict) -> dict:
    """
    Takes weak bullet points from resume and rewrites them to be strong,
    metric-driven, ATS-friendly bullet points.
    """
    api_key = _get_api_key()
    job_level = analysis.get('job_level', 'mid-level')
    
    fallback = {
      "rewrites": [],
      "general_tips": [
        "Start each bullet with a strong action verb",
        "Add numbers and percentages wherever possible",
        "Focus on impact, not just tasks"
      ],
      "power_words_added": []
    }
    
    if not api_key:
        return fallback
        
    prompt = f"""You are an elite, premium Executive Resume Writer. Your singular goal is to take weak, average bullet points from the resume text below and rewrite them into highly impactful, metric-driven, professional achievements for a {job_level} role.
Make the user feel like their resume was magically transformed by an expert. Use strong action verbs. Quantify with realistic numbers if none exist (e.g., increased efficiency by 20%). Focus on business impact. Keep it concise but deeply impressive. Generate exactly 3-4 rewrites maximum for speed.

Resume Text (first 1500 chars):
{resume_text[:1500]}

Return EXACTLY this JSON structure:
{{
  "rewrites": [
    {{
      "original": "Worked on various projects",
      "improved": "Spearheaded 3 high-impact cross-functional projects, accelerating deployment time by 40% and saving $50k annually",
      "section": "Experience",
      "impact": "Demonstrates elite leadership and bottom-line impact"
    }}
  ],
  "general_tips": [
    "Always lead with business metrics and KPIs.",
    "Eliminate passive voice and weak 'assisted/helped' verbs."
  ],
  "power_words_added": ["Spearheaded", "Accelerated", "Orchestrated"]
}}
Return ONLY valid JSON, no markdown formatting.
"""

    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'temperature': 0.7,
            'maxOutputTokens': 800,
        }
    }
    
    # Try the fastest models first
    FAST_MODELS = ["gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash-lite"]
    for model in FAST_MODELS:
        try:
            result = await _call_gemini(api_key, model, payload)
            output_text = _extract_text_from_response(result)
            if not output_text:
                continue
                
            cleaned = output_text.strip()
            for fence in ['```json', '```JSON', '```']:
                if cleaned.startswith(fence):
                    cleaned = cleaned[len(fence):]
                    if cleaned.endswith('```'):
                        cleaned = cleaned[:-3]
                    cleaned = cleaned.strip()
                    break
                    
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict) and "rewrites" in parsed:
                    return parsed
            except json.JSONDecodeError:
                pass
                
        except Exception:
            continue
            
    return fallback


async def generate_job_market_insights(analysis: dict) -> dict:
    """
    Uses Gemini to generate realistic job market insights based on 
    user's extracted skills and job level.
    """
    api_key = _get_api_key()
    job_level = analysis.get('job_level', 'mid-level')
    extracted_skills = analysis.get('extracted_skills', [])
    section_scores = analysis.get('section_scores', {})
    
    fallback = {
      "top_matching_roles": [],
      "skill_demand_trends": [],
      "market_summary": "Unable to generate insights. Please try again.",
      "recommended_next_skill": "",
      "job_search_tip": "Keep your LinkedIn profile updated and apply consistently."
    }
    
    if not api_key:
        return fallback
        
    prompt = f"""You are a top-tier Indian Job Market Analyst. Generate deep, highly accurate, and extremely impressive insights for a {job_level} profile operating in the Indian tech ecosystem.
Make the user feel like they just got a premium consultation from an elite recruitment agency. Give realistic, highly specific salary ranges (e.g., 18-24 LPA) and specific tech hubs (e.g., HSR Layout, Cyber City). Keep responses extremely concise but impactful.

Extracted Skills: {', '.join(extracted_skills[:15])}

Return EXACTLY this JSON structure:
{{
  "top_matching_roles": [
    {{
      "title": "Senior Backend Architect",
      "match_percentage": 92,
      "avg_salary_india": "24-35 LPA",
      "demand": "Very High",
      "reason": "Exceptional alignment with your system design and Python expertise."
    }}
  ],
  "skill_demand_trends": [
    {{
      "skill": "FastAPI / Node.js",
      "trend": "Surging",
      "demand_level": "Critical",
      "insight": "Indian tech product companies are migrating to these frameworks, creating a 40% supply deficit."
    }}
  ],
  "market_summary": "Your profile is exceptionally positioned for premium product-based companies and well-funded startups in Bangalore and Pune. With targeted upskilling, you can easily command top-tier compensation.",
  "recommended_next_skill": "System Design / Cloud Architecture (AWS/GCP)",
  "job_search_tip": "Target Series B+ startups on Instahyre and leverage Direct Messages to VP of Engineering on LinkedIn rather than blind applications."
}}
Return ONLY valid JSON, no markdown formatting.
"""

    payload = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'temperature': 0.6,
            'maxOutputTokens': 800,
        }
    }
    
    # Try the fastest models first
    FAST_MODELS = ["gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash-lite"]
    for model in FAST_MODELS:
        try:
            result = await _call_gemini(api_key, model, payload)
            output_text = _extract_text_from_response(result)
            if not output_text:
                continue
                
            cleaned = output_text.strip()
            for fence in ['```json', '```JSON', '```']:
                if cleaned.startswith(fence):
                    cleaned = cleaned[len(fence):]
                    if cleaned.endswith('```'):
                        cleaned = cleaned[:-3]
                    cleaned = cleaned.strip()
                    break
                    
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict) and "top_matching_roles" in parsed:
                    return parsed
            except json.JSONDecodeError:
                pass
                
        except Exception:
            continue
            
    return fallback
