from datetime import datetime
from typing import Optional, Dict, Any
from config.database import db_manager
from config.logger import logger
from nlp.preprocessing import TextPreprocessor
from nlp.skill_extractor import extract_skills, extract_experience_years, extract_education_level
from nlp.semantic_matcher import SemanticMatcher
from nlp.keyword_analyzer import EnhancedKeywordAnalyzer
from nlp.section_analyzer import SectionAnalyzer
from services.bert_matcher_service import BertMatcher
from nlp.ats_checker import compute_ats_score
from nlp.resume_scorer import compute_score, compute_selection_probability
from services.job_level_service import get_job_profile
from utils.suggestions_generator import (
    generate_suggestions,
    generate_weakword_suggestions,
    generate_metrics_suggestions,
    generate_action_verb_suggestions,
    generate_section_improvement_suggestions
)


# ✅ Safe DB getter
def get_db_safe():
    try:
        return db_manager.get_db()
    except Exception:
        return None


async def save_resume_record(
    user_id: str,
    filename: str,
    raw_text: str,
    extracted_text: str,
    mode: str,
    job_level: Optional[str],
    result: Dict[str, Any]
):
    """Save resume and analysis results to database."""
    try:
        db = get_db_safe()

        # ✅ if DB not connected → skip
        if db is None:
            logger.warning("Database not available, skipping save operation")
            return None

        record = {
            'user_id': user_id,
            'filename': filename,
            'raw_text': raw_text,
            'extracted_text': extracted_text,
            'mode': mode,
            'job_level': job_level,
            'analysis': result,
            'created_at': datetime.utcnow(),
        }

        res = await db["resumes"].insert_one(record)

        logger.info(f"Resume saved: {res.inserted_id}")
        return str(res.inserted_id)

    except Exception as e:
        logger.error(f"Error saving resume record: {str(e)}")
        return None  # ✅ fail-safe


async def run_analysis(
    user_id: str,
    filename: str,
    content: str,
    mode: str = 'normal',
    job_level: Optional[str] = None,
    job_description: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run comprehensive resume analysis with enhanced NLP and section-wise scoring.
    
    Args:
        user_id: User ID
        filename: Resume filename
        content: Resume content
        mode: 'normal' or 'job-level'
        job_level: Target job level for job-level mode
        job_description: Optional JD text for matching
    
    Returns:
        Comprehensive analysis result dictionary
    """

    try:
        # 🔹 Initialize processors
        preprocessor = TextPreprocessor()
        keyword_analyzer = EnhancedKeywordAnalyzer()
        section_analyzer = SectionAnalyzer()
        
        try:
            matcher = BertMatcher()
        except Exception as e:
            logger.warning(f"BertMatcher initialization failed, falling back to SemanticMatcher: {str(e)}")
            matcher = SemanticMatcher()

        import time
        start_time = time.time()

        # 🔹 Step 1: Clean text
        normalized_resume = preprocessor.clean_text(content)

        # 🔹 Step 2: Extract skills (existing logic)
        found_skills, skill_library = extract_skills(normalized_resume)

        # 🔹 Step 3: Enhanced keyword analysis
        keyword_analysis = keyword_analyzer.extract_and_analyze_keywords(
            normalized_resume,
            max_keywords=50
        )
        top_keywords = keyword_analysis.get('top_keywords', [])
        technical_keywords = keyword_analysis.get('technical_keywords', [])
        soft_skills = keyword_analysis.get('soft_skills', [])

        # 🔹 Step 4: Detect weak words
        weak_words_list = keyword_analyzer.detect_weak_words(content)
        weak_word_count = len(weak_words_list)

        # 🔹 Step 5: Extract action verbs
        action_verbs = keyword_analyzer.extract_action_verbs(content)
        action_verb_list = [verb for verb, _ in action_verbs]

        # 🔹 Step 6: Identify metrics
        metrics = keyword_analyzer.identify_quantifiable_metrics(content)

        # 🔹 Step 7: Section-wise analysis and scoring
        section_scores = section_analyzer.score_sections(content)
        section_quality_assessment = section_analyzer.get_section_quality_assessment(content)

        # 🔹 Step 8: Find missing keywords
        job_profile = None
        if mode == 'job-level' and job_level:
            job_profile = get_job_profile(job_level)

        missing_keywords_analysis = keyword_analyzer.find_missing_keywords(
            normalized_resume,
            job_profile
        )

        # 🔹 Step 9: Job-level logic
        if job_description:
            # If job_description is provided, it overrides general labels for matching
            requirement_text = job_description
            required_skills = [s.lower() for s in skill_library][:15] # Default fallback
            target_experience = 3
            missing_skills = missing_keywords_analysis.get('top_missing', [])[:10]
        elif mode == 'job-level' and job_level:
            if job_profile:
                required_skills = [s.lower() for s in job_profile.get('required_skills', [])]
                target_experience = float(job_profile.get('experience_years', 1))
                missing_skills = [s for s in required_skills if s not in found_skills]
                requirement_text = job_profile.get('name', 'Job')
            else:
                required_skills = [s.lower() for s in skill_library][:10]
                target_experience = 3
                missing_skills = [s for s in required_skills if s not in found_skills][:10]
                requirement_text = "Job profile"
        else:
            required_skills = [s.lower() for s in skill_library]
            target_experience = 3
            missing_skills = missing_keywords_analysis.get('top_missing', [])[:10]
            requirement_text = "General resume"

        # 🔹 Step 10: Calculate individual scores
        skill_score = min(100.0, len(found_skills) / max(1, len(required_skills)) * 100)

        exp_years = extract_experience_years(content)
        exp_ratio = exp_years / target_experience if target_experience > 0 else 1.0
        experience_score = round(max(0, min(1, exp_ratio)) * 100, 1)

        edu_level = extract_education_level(content)
        edu_score_map = {
            'phd': 100, 'master': 90, 'bachelor': 80,
            'diploma': 65, 'high school': 50
        }
        education_score = edu_score_map.get(edu_level.lower(), 60)

        semantic_score = matcher.similarity_score(content, requirement_text)
        ats_score = compute_ats_score(content)

        # 🔹 Step 11: Composite scoring
        scoring = compute_score(
            skill_score,
            experience_score,
            education_score,
            mode,
            job_level.lower() if job_level else None
        )

        match_score = scoring['final']
        selection_probability = compute_selection_probability(
            match_score, ats_score, semantic_score
        )

        # 🔹 Step 12: Generate enhanced suggestions
        base_suggestions = generate_suggestions(
            missing_skills,
            scoring,
            ats_score,
            top_keywords,
            mode,
            job_level,
            content,
            section_scores,
            weak_words_list
        )

        # Add weak word suggestions
        weak_word_suggestions = generate_weakword_suggestions(weak_words_list)
        
        # Add metrics suggestions
        metrics_suggestions = generate_metrics_suggestions(content)
        
        # Add action verb suggestions
        action_verb_suggestions = generate_action_verb_suggestions(content)

        # Combine all suggestions (avoid duplicates)
        all_suggestions = base_suggestions + weak_word_suggestions + metrics_suggestions + action_verb_suggestions
        final_suggestions = list(dict.fromkeys(all_suggestions))[:12]  # Remove duplicates, limit to 12

        # 🔹 Step 13: Section improvement suggestions
        section_issues = {}
        for section_name in ['skills', 'experience', 'projects', 'education']:
            section_analysis = section_analyzer.analyze_sections(content).get(section_name, {})
            section_issues[section_name] = section_analysis.get('quality_issues', [])

        section_suggestions = generate_section_improvement_suggestions(section_scores, section_issues)

        # 🔹 Step 14: Graph data
        graph_data = {
            'score_chart': [
                {'label': 'Skills', 'value': scoring['skills']},
                {'label': 'Experience', 'value': scoring['experience']},
                {'label': 'Education', 'value': scoring['education']},
            ],
            'skill_comparison': [
                {'label': 'Found', 'value': len(found_skills)},
                {'label': 'Missing', 'value': len(missing_skills)},
            ],
            'section_scores': [
                {'label': 'Skills', 'value': section_scores.get('skills', 0)},
                {'label': 'Experience', 'value': section_scores.get('experience', 0)},
                {'label': 'Projects', 'value': section_scores.get('projects', 0)},
                {'label': 'Education', 'value': section_scores.get('education', 0)},
            ]
        }

        processing_time = time.time() - start_time

        # 🔹 Step 15: Final result
        result = {
            'mode': mode,
            'job_level': job_level,
            'match_score': round(match_score, 1),
            'score_breakdown': scoring,
            'section_scores': section_scores,
            'section_quality': section_quality_assessment,
            'graph_data': graph_data,
            'missing_skills': missing_skills,
            'top_keywords': top_keywords[:20],
            'technical_keywords': technical_keywords,
            'soft_skills': soft_skills,
            'action_verbs': action_verb_list[:15],
            'quantifiable_metrics': metrics,
            'weak_words_detected': weak_word_count,
            'weak_words_sample': weak_words_list[:5],
            'ats_score': round(ats_score, 1),
            'semantic_score': round(semantic_score, 1),
            'selection_probability': selection_probability,
            'suggestions': final_suggestions,
            'section_suggestions': section_suggestions,
            'extracted_skills': found_skills,
            'extracted_experience_years': exp_years,
            'extracted_education_level': edu_level,
            'keyword_presence_percentage': missing_keywords_analysis.get('presence_percentage', 0),
        }

        # 🔹 Step 16: Save to database
        record_id = await save_resume_record(
            user_id,
            filename,
            content,
            normalized_resume,
            mode,
            job_level,
            result
        )

        if record_id:
            result['analysis_id'] = record_id

        logger.info(f"Analysis done: {filename} score={match_score} time={processing_time:.2f}s")
        return result

    except Exception as e:
        logger.error(f"Analysis error: {str(e)}", exc_info=True)
        raise