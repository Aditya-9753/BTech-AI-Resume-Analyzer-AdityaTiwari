from typing import Dict

JOB_LEVEL_SCORING = {
    'internship': {'skills': 0.35, 'experience': 0.15, 'education': 0.50},
    'fresher': {'skills': 0.40, 'experience': 0.15, 'education': 0.45},
    'junior': {'skills': 0.45, 'experience': 0.20, 'education': 0.35},
    'mid-level': {'skills': 0.40, 'experience': 0.30, 'education': 0.30},
    'senior': {'skills': 0.35, 'experience': 0.40, 'education': 0.25},
    'team lead': {'skills': 0.30, 'experience': 0.45, 'education': 0.25},
    'manager': {'skills': 0.25, 'experience': 0.50, 'education': 0.25},
}


def compute_score(skill_score: float, experience_score: float, education_score: float, mode: str, job_level: str = None) -> Dict:
    """
    Compute composite score based on weighted components.
    
    Args:
        skill_score: Skills match score (0-100)
        experience_score: Experience match score (0-100)
        education_score: Education level score (0-100)
        mode: 'normal' or 'job-level'
        job_level: Job level for job-level mode
    
    Returns:
        Dict with individual and final scores
    """
    # Ensure scores are within bounds
    skill_score = max(0, min(100, skill_score))
    experience_score = max(0, min(100, experience_score))
    education_score = max(0, min(100, education_score))
    
    # Determine weights
    if mode == 'job-level' and job_level:
        job_level_normalized = job_level.lower().strip().replace('_', '-')
        weights = JOB_LEVEL_SCORING.get(job_level_normalized, {'skills': 0.4, 'experience': 0.3, 'education': 0.3})
    else:
        weights = {'skills': 0.4, 'experience': 0.3, 'education': 0.3}
    
    # Calculate composite score
    composite = (
        skill_score * weights['skills'] +
        experience_score * weights['experience'] +
        education_score * weights['education']
    )
    
    return {
        'skills': round(skill_score, 1),
        'experience': round(experience_score, 1),
        'education': round(education_score, 1),
        'weights': weights,
        'final': round(composite, 1),
    }


def compute_selection_probability(match_score: float, ats_score: float, semantic_score: float) -> float:
    """
    Calculate probability of resume shortlisting.
    
    Formula: (Match Score × 0.65) + (ATS Score × 0.20) + (Semantic Score × 0.15)
    
    Args:
        match_score: Overall match score (0-100)
        ats_score: ATS compatibility score (0-100)
        semantic_score: Semantic similarity score (0-100)
    
    Returns:
        Probability value (0-100)
    """
    # Ensure all inputs are within bounds
    match_score = max(0, min(100, match_score))
    ats_score = max(0, min(100, ats_score))
    semantic_score = max(0, min(100, semantic_score))
    
    prob = (match_score * 0.65) + (ats_score * 0.20) + (semantic_score * 0.15)
    
    return round(min(max(prob, 0), 100), 1)
