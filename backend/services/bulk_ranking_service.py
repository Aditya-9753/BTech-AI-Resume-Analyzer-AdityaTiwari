import re
from typing import List, Dict, Any
from nlp.preprocessing import TextPreprocessor
from nlp.skill_extractor import extract_skills, extract_experience_years, extract_education_level
from nlp.semantic_matcher import SemanticMatcher
from config.logger import logger


def _normalize_text(text: str) -> str:
    return re.sub(r'\s+', ' ', text or '').strip().lower()


def _education_score(level: str) -> float:
    mapping = {
        'phd': 100.0,
        'master': 90.0,
        'bachelor': 80.0,
        'diploma': 65.0,
        'high school': 50.0,
    }
    return mapping.get(level.lower(), 60.0)


async def rank_resumes(job_description: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not job_description or not candidates:
        return []

    matcher = SemanticMatcher()
    preprocessor = TextPreprocessor()

    job_description_normalized = _normalize_text(preprocessor.clean_text(job_description))
    required_skills, _ = extract_skills(job_description_normalized)

    ranked = []
    default_target_experience = 3.0

    for candidate in candidates:
        text = candidate.get('text', '')
        filename = candidate.get('filename', 'unknown')

        normalized_resume = _normalize_text(preprocessor.clean_text(text))
        resume_skills, _ = extract_skills(normalized_resume)
        matched_skills = [skill for skill in resume_skills if skill in required_skills]
        missing_skills = [skill for skill in required_skills if skill not in resume_skills]

        semantic_score = matcher.similarity_score(normalized_resume, job_description_normalized)
        skill_overlap = (len(matched_skills) / max(1, len(required_skills))) * 100 if required_skills else 0.0

        experience_years = extract_experience_years(text)
        experience_score = min(100.0, (experience_years / default_target_experience) * 100.0)

        education_level = extract_education_level(text)
        education_score = _education_score(education_level)

        overall_score = (
            semantic_score * 0.40
            + skill_overlap * 0.35
            + experience_score * 0.15
            + education_score * 0.10
        )

        ranked.append({
            'filename': filename,
            'overall_score': round(overall_score, 1),
            'semantic_score': round(semantic_score, 1),
            'skill_overlap': round(skill_overlap, 1),
            'experience_score': round(experience_score, 1),
            'education_score': round(education_score, 1),
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'summary': {
                'experience_years': experience_years,
                'education_level': education_level,
            },
        })

    ranked.sort(key=lambda item: item['overall_score'], reverse=True)
    logger.info(f'Ranked {len(ranked)} resumes for bulk ranking request')
    return ranked
