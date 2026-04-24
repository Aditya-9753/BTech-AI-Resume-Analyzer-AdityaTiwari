from typing import List, Dict, Any
from config.logger import logger
from nlp.keyword_analyzer import EnhancedKeywordAnalyzer


def generate_suggestions(
    missing_skills: List[str],
    score_breakdown: Dict[str, float],
    ats_score: float,
    found_keywords: List[str],
    mode: str = 'normal',
    job_level: str = None,
    resume_text: str = None,
    section_scores: Dict[str, float] = None,
    weak_words: List[Dict] = None
) -> List[str]:
    """
    Generate AI-powered suggestions to improve resume based on analysis results.

    This function analyzes the resume analysis results and provides actionable,
    professional suggestions to improve match scores and overall resume quality.

    Args:
        missing_skills: List of skills not found in the resume
        score_breakdown: Dictionary with skills, experience, education scores
        ats_score: ATS compatibility score (0-100)
        found_keywords: List of keywords found in resume
        mode: Analysis mode ('normal' or 'job-level')
        job_level: Target job level if job-level mode

    Returns:
        List of actionable suggestions in English
    """
    suggestions = []

    try:
        # Skill-based suggestions
        if missing_skills:
            if len(missing_skills) >= 5:
                top_missing = missing_skills[:5]
                suggestions.append(
                    f"🚀 Add these top 5 skills to your resume: {', '.join(top_missing)}. "
                    f"This could increase your match score by 15-20 points."
                )
            else:
                skills_str = ', '.join(missing_skills)
                suggestions.append(
                    f"🎯 Highlight these skills more prominently: {skills_str}. "
                    f"Consider adding specific examples or projects demonstrating these abilities."
                )

        # Experience-based suggestions
        exp_score = score_breakdown.get('experience', 0)
        if exp_score < 50:
            suggestions.append(
                "💼 Strengthen your experience section by quantifying achievements. "
                "Include specific metrics, project outcomes, and leadership roles. "
                "Experience score improvements can significantly boost your overall match score."
            )

        # Education-based suggestions
        edu_score = score_breakdown.get('education', 0)
        if edu_score < 70:
            suggestions.append(
                "🎓 Highlight relevant coursework, certifications, and educational achievements. "
                "If you have advanced degrees or specialized training, ensure they are prominently displayed."
            )

        # ATS compatibility suggestions
        if ats_score < 80:
            ats_suggestions = []
            if ats_score <= 60:
                ats_suggestions.append("remove tables, images, and complex formatting")
            if ats_score <= 40:
                ats_suggestions.append("use standard fonts and clear section headers")
            if ats_suggestions:
                suggestions.append(
                    f"⚙️ Improve ATS compatibility by {', '.join(ats_suggestions)}. "
                    f"Current ATS score: {ats_score:.1f}/100"
                )

        # Keyword optimization suggestions
        if found_keywords and len(found_keywords) < 10:
            suggestions.append(
                "🔍 Incorporate more industry-specific keywords naturally throughout your resume. "
                "Research job descriptions for your target role and identify commonly used terms."
            )

        # Job-level specific suggestions
        if mode == 'job-level' and job_level:
            level_suggestions = _get_job_level_suggestions(job_level, score_breakdown)
            suggestions.extend(level_suggestions)

        # General improvement suggestions
        general_suggestions = _get_general_improvements(score_breakdown, ats_score)
        suggestions.extend(general_suggestions)

        # Ensure we have at least some suggestions
        if not suggestions:
            suggestions.append(
                "✅ Your resume analysis is complete. Consider tailoring your resume "
                "for specific job applications to further optimize your match scores."
            )

        return suggestions[:10]  # Limit to top 10 suggestions

    except Exception as e:
        logger.error(f"Error generating suggestions: {str(e)}")
        return [
            "❌ Unable to generate specific suggestions. Please review your resume manually.",
            "💡 Focus on clearly highlighting your skills, experience, and achievements."
        ]


def _get_job_level_suggestions(job_level: str, score_breakdown: Dict[str, float]) -> List[str]:
    """Generate job-level specific suggestions."""
    suggestions = []
    job_level_lower = job_level.lower()

    if 'senior' in job_level_lower or 'lead' in job_level_lower:
        if score_breakdown.get('experience', 0) < 60:
            suggestions.append(
                "👨‍💼 For senior roles, emphasize leadership experience, "
                "team management, and complex project delivery."
            )
        suggestions.append(
            "🏆 Highlight mentoring, architecture decisions, and cross-functional collaboration."
        )

    elif 'mid' in job_level_lower or 'intermediate' in job_level_lower:
        suggestions.append(
            "🔧 Demonstrate technical depth with specific technologies and frameworks. "
            "Include examples of problem-solving and independent project work."
        )

    elif 'junior' in job_level_lower or 'entry' in job_level_lower:
        suggestions.append(
            "🌱 Focus on relevant coursework, personal projects, and internships. "
            "Highlight eagerness to learn and basic technical competencies."
        )

    elif 'fresher' in job_level_lower:
        suggestions.append(
            "🎓 Emphasize academic achievements, personal projects, and relevant coursework. "
            "Include any internships, volunteer work, or self-learning initiatives."
        )

    return suggestions


def _get_general_improvements(score_breakdown: Dict[str, float], ats_score: float) -> List[str]:
    """Generate general resume improvement suggestions."""
    suggestions = []

    # Overall score analysis
    numeric_values = [value for value in score_breakdown.values() if isinstance(value, (int, float))]
    avg_score = sum(numeric_values) / len(numeric_values) if numeric_values else 0

    if avg_score < 60:
        suggestions.append(
            "📈 Your overall scores suggest room for improvement. "
            "Consider working on multiple areas: skills, experience, and education."
        )

    # Length and conciseness
    suggestions.append(
        "✂️ Keep your resume concise (1-2 pages) while including all relevant information. "
        "Use bullet points and quantify achievements where possible."
    )

    # Formatting and readability
    suggestions.append(
        "📋 Use clear section headers and consistent formatting. "
        "Ensure your contact information is prominently displayed at the top."
    )

    # Tailoring suggestion
    suggestions.append(
        "🎯 Customize your resume for each job application. "
        "Match keywords from the job description and emphasize relevant experience."
    )

    return suggestions


def generate_quick_tips(missing_skills: List[str], current_score: float) -> List[str]:
    """
    Generate quick improvement tips based on current analysis.

    Args:
        missing_skills: Skills identified as missing
        current_score: Current match score

    Returns:
        List of quick tips
    """
    tips = []

    if current_score < 50:
        tips.append("🔴 Focus on core requirements first - skills and experience are critical")
    elif current_score < 70:
        tips.append("🟡 Good foundation! Enhance with specific examples and metrics")
    else:
        tips.append("🟢 Strong resume! Fine-tune for specific job applications")

    if missing_skills:
        tips.append(f"🎯 Priority skills to add: {', '.join(missing_skills[:3])}")

    tips.append("⚡ Quick win: Add quantifiable achievements (e.g., 'Increased efficiency by 30%')")

    return tips


def generate_weakword_suggestions(weak_words: List[Dict]) -> List[str]:
    """
    Generate suggestions to replace weak words with stronger alternatives.

    Args:
        weak_words: List of weak words detected with suggestions

    Returns:
        List of suggestion strings
    """
    suggestions = []

    if not weak_words:
        return []

    # Group by weak word pattern
    weak_word_groups = {}
    for item in weak_words:
        weak = item['weak_word']
        if weak not in weak_word_groups:
            weak_word_groups[weak] = []
        weak_word_groups[weak].append(item['suggestions'][0])

    # Generate suggestions
    for weak_word, strong_words in list(weak_word_groups.items())[:5]:
        unique_suggestions = list(set(strong_words))[:3]
        suggestion = (
            f"💪 Replace '{weak_word}' with stronger words: {', '.join(unique_suggestions)}. "
            f"This makes your resume more impactful and achievement-focused."
        )
        suggestions.append(suggestion)

    return suggestions


def generate_metrics_suggestions(resume_text: str) -> List[str]:
    """
    Suggest adding quantifiable metrics to resume.

    Args:
        resume_text: Resume text

    Returns:
        List of suggestions for adding metrics
    """
    suggestions = []

    # Count percentage metrics
    percentage_count = len([w for w in resume_text.split() if '%' in w])

    # Count number metrics
    number_metrics = len([w for w in resume_text.lower().split() 
                         if (w.isdigit() or 'million' in w or 'thousand' in w)])

    if percentage_count < 2 and number_metrics < 3:
        suggestions.append(
            "📊 Add quantifiable metrics: 'Increased X by Y%', 'Reduced Z by N%', "
            "'Managed $X budget', 'Led team of X people'. "
            "Numbers make achievements much more compelling."
        )

    if percentage_count == 0:
        suggestions.append(
            "🎯 Use percentages to show impact: 'Improved performance by 25%', "
            "'Reduced errors by 40%', 'Increased revenue by 15%'."
        )

    if number_metrics < 2:
        suggestions.append(
            "🔢 Include scale metrics: 'Managed 5-person team', 'Worked with $2M budget', "
            "'Served 10,000+ customers'."
        )

    return suggestions


def generate_action_verb_suggestions(resume_text: str) -> List[str]:
    """
    Suggest using more powerful action verbs.

    Args:
        resume_text: Resume text

    Returns:
        List of action verb suggestions
    """
    suggestions = []

    # Count action verbs
    strong_verbs = [
        'developed', 'built', 'created', 'engineered', 'designed', 'led', 'managed',
        'directed', 'spearheaded', 'drove', 'improved', 'optimized', 'enhanced',
        'accelerated', 'increased', 'achieved', 'delivered', 'implemented'
    ]

    verb_count = sum(1 for verb in strong_verbs if verb in resume_text.lower())

    if verb_count < 5:
        suggestions.append(
            "✨ Start bullet points with action verbs: developed, built, led, managed, designed, etc. "
            "This demonstrates active contribution rather than passive involvement."
        )

    if 'responsible for' in resume_text.lower() or 'was in charge of' in resume_text.lower():
        suggestions.append(
            "🎯 Replace 'responsible for' with active verbs like 'led', 'managed', "
            "'spearheaded', 'owned'. Active language shows stronger accountability."
        )

    return suggestions


def generate_section_improvement_suggestions(section_scores: Dict[str, float], 
                                             section_issues: Dict[str, List[str]] = None) -> Dict[str, List[str]]:
    """
    Generate targeted suggestions for each resume section.

    Args:
        section_scores: Scores for each section
        section_issues: Quality issues for each section

    Returns:
        Dict with suggestions keyed by section name
    """
    section_suggestions = {}

    for section, score in section_scores.items():
        section_suggestions[section] = []

        if score < 50:
            section_suggestions[section].append(
                f"🔴 {section.capitalize()} section needs significant improvement (score: {score}/100). "
                f"Add more content and details."
            )
        elif score < 70:
            section_suggestions[section].append(
                f"🟡 {section.capitalize()} section is okay (score: {score}/100). "
                f"Consider adding more specific examples and achievements."
            )
        else:
            section_suggestions[section].append(
                f"🟢 {section.capitalize()} section looks good! (score: {score}/100)"
            )

        # Add specific issues if provided
        if section_issues and section in section_issues:
            for issue in section_issues[section][:2]:  # Top 2 issues
                section_suggestions[section].append(f"• {issue}")

    return section_suggestions
