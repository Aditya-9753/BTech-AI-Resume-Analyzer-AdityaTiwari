"""
Section-wise Resume Analysis Module
Analyzes and scores different sections of resume separately.
"""

import re
from typing import Dict, List, Tuple
from config.logger import logger


class SectionAnalyzer:
    """Analyzes and scores different resume sections."""

    # Section detection patterns
    SECTION_KEYWORDS = {
        'skills': [
            'skills', 'technical skills', 'competencies', 'expertise',
            'tools', 'technologies', 'proficiencies', 'capabilities'
        ],
        'experience': [
            'experience', 'work experience', 'professional experience',
            'employment', 'career history', 'work history', 'professional background'
        ],
        'projects': [
            'projects', 'personal projects', 'key projects', 'portfolio',
            'project experience', 'side projects', 'academic projects'
        ],
        'education': [
            'education', 'educational background', 'academic background',
            'qualifications', 'academic qualifications', 'degrees', 'certifications'
        ]
    }

    def analyze_sections(self, text: str) -> Dict[str, Dict]:
        """
        Analyze different sections of resume.

        Args:
            text: Full resume text

        Returns:
            Dict with analysis for each section
        """
        sections = self._extract_sections(text)
        section_analysis = {}

        for section_name, section_content in sections.items():
            section_analysis[section_name] = self._analyze_section(
                section_name,
                section_content,
                text
            )

        return section_analysis

    def score_sections(self, text: str) -> Dict[str, float]:
        """
        Generate scores for each major resume section.

        Args:
            text: Resume text

        Returns:
            Dict with section scores (0-100)
        """
        sections = self._extract_sections(text)
        scores = {
            'skills': 0.0,
            'experience': 0.0,
            'projects': 0.0,
            'education': 0.0
        }

        # Skills section score
        if 'skills' in sections and sections['skills'].strip():
            scores['skills'] = self._score_skills_section(sections['skills'], text)
        else:
            scores['skills'] = 30.0  # Penalty for missing skills section

        # Experience section score
        if 'experience' in sections and sections['experience'].strip():
            scores['experience'] = self._score_experience_section(sections['experience'])
        else:
            scores['experience'] = 40.0  # Penalty for missing experience

        # Projects section score
        if 'projects' in sections and sections['projects'].strip():
            scores['projects'] = self._score_projects_section(sections['projects'])
        else:
            scores['projects'] = 50.0  # Less critical if missing

        # Education section score
        if 'education' in sections and sections['education'].strip():
            scores['education'] = self._score_education_section(sections['education'])
        else:
            scores['education'] = 40.0  # Penalty for missing education

        # Round to 1 decimal
        return {k: round(v, 1) for k, v in scores.items()}

    def get_section_quality_assessment(self, text: str) -> Dict[str, str]:
        """
        Get quality assessment for each section.

        Args:
            text: Resume text

        Returns:
            Dict with quality descriptions ('poor', 'average', 'good', 'excellent')
        """
        scores = self.score_sections(text)
        assessment = {}

        for section, score in scores.items():
            if score >= 80:
                assessment[section] = 'excellent'
            elif score >= 65:
                assessment[section] = 'good'
            elif score >= 50:
                assessment[section] = 'average'
            else:
                assessment[section] = 'poor'

        return assessment

    def _extract_sections(self, text: str) -> Dict[str, str]:
        """Extract different sections from resume text."""
        sections = {
            'skills': '',
            'experience': '',
            'projects': '',
            'education': '',
            'general': text
        }

        lines = text.split('\n')
        current_section = 'general'
        section_content = []

        for line in lines:
            line_lower = line.lower().strip()

            # Check if this line is a section header
            found_section = False
            for section_name, keywords in self.SECTION_KEYWORDS.items():
                for keyword in keywords:
                    if re.match(rf'^\s*{re.escape(keyword)}\s*[:]*\s*$', line_lower):
                        # Save previous section
                        if current_section != 'general':
                            sections[current_section] = '\n'.join(section_content)
                        current_section = section_name
                        section_content = []
                        found_section = True
                        break
                if found_section:
                    break

            # Add line to current section
            if not found_section and line.strip():
                section_content.append(line)

        # Save last section
        if section_content and current_section != 'general':
            sections[current_section] = '\n'.join(section_content)

        return sections

    def _analyze_section(self, section_name: str, section_content: str, full_text: str) -> Dict:
        """Detailed analysis of a specific section."""
        if not section_content.strip():
            return {
                'present': False,
                'content_length': 0,
                'line_count': 0,
                'quality_issues': [f'{section_name.capitalize()} section is missing or empty']
            }

        lines = [l.strip() for l in section_content.split('\n') if l.strip()]
        char_count = len(section_content)

        quality_issues = []

        # Analyze based on section type
        if section_name == 'skills':
            quality_issues = self._analyze_skills_quality(section_content)
        elif section_name == 'experience':
            quality_issues = self._analyze_experience_quality(section_content)
        elif section_name == 'projects':
            quality_issues = self._analyze_projects_quality(section_content)
        elif section_name == 'education':
            quality_issues = self._analyze_education_quality(section_content)

        return {
            'present': True,
            'content_length': char_count,
            'line_count': len(lines),
            'quality_issues': quality_issues,
            'snippet': section_content[:200] + '...' if len(section_content) > 200 else section_content
        }

    def _score_skills_section(self, skills_content: str, full_text: str) -> float:
        """Score the skills section."""
        score = 50.0

        # Check content length (should have substantial content)
        if len(skills_content) > 200:
            score += 15.0
        elif len(skills_content) > 100:
            score += 10.0

        # Check for variety (multiple skill categories)
        skill_lines = [l.strip() for l in skills_content.split('\n') if l.strip()]
        if len(skill_lines) >= 5:
            score += 20.0
        elif len(skill_lines) >= 3:
            score += 10.0

        # Check for technical terms
        tech_keywords = ['python', 'java', 'javascript', 'sql', 'react', 'aws', 'docker', 'mongodb']
        if any(kw in skills_content.lower() for kw in tech_keywords):
            score += 10.0

        # Check for soft skills
        soft_keywords = ['leadership', 'communication', 'teamwork', 'problem solving']
        if any(kw in skills_content.lower() for kw in soft_keywords):
            score += 5.0

        return min(100.0, score)

    def _score_experience_section(self, exp_content: str) -> float:
        """Score the experience section."""
        score = 50.0

        # Check content length
        if len(exp_content) > 500:
            score += 20.0
        elif len(exp_content) > 300:
            score += 15.0
        elif len(exp_content) > 150:
            score += 10.0

        # Check for multiple positions (multiple job entries)
        # Looking for patterns like position titles or company names
        entry_patterns = len(re.findall(r'\b(?:engineer|developer|manager|analyst|coordinator)\b', exp_content.lower()))
        if entry_patterns >= 3:
            score += 15.0
        elif entry_patterns >= 2:
            score += 10.0

        # Check for quantifiable metrics and achievements
        metrics = re.findall(r'\b\d+\s*(?:%|x|million|thousand|k|m)\b', exp_content.lower())
        if len(metrics) >= 3:
            score += 15.0
        elif len(metrics) >= 1:
            score += 10.0

        # Check for action verbs
        action_verbs = ['developed', 'led', 'managed', 'improved', 'implemented', 'designed']
        verb_count = sum(1 for verb in action_verbs if verb in exp_content.lower())
        if verb_count >= 3:
            score += 10.0

        # Check for specific technologies
        if any(tech in exp_content.lower() for tech in ['api', 'database', 'framework', 'system']):
            score += 5.0

        return min(100.0, score)

    def _score_projects_section(self, projects_content: str) -> float:
        """Score the projects section."""
        score = 50.0

        # Check content length
        if len(projects_content) > 300:
            score += 15.0
        elif len(projects_content) > 150:
            score += 10.0

        # Check for multiple projects
        project_count = len(re.findall(r'\b(?:project|built|created|developed)\b', projects_content.lower()))
        if project_count >= 2:
            score += 15.0

        # Check for technologies mentioned
        tech_keywords = ['python', 'javascript', 'react', 'github', 'api', 'database']
        tech_count = sum(1 for tech in tech_keywords if tech in projects_content.lower())
        if tech_count >= 2:
            score += 15.0

        # Check for results/impact
        if any(kw in projects_content.lower() for kw in ['improved', 'reduced', 'increased', 'optimized']):
            score += 10.0

        return min(100.0, score)

    def _score_education_section(self, edu_content: str) -> float:
        """Score the education section."""
        score = 50.0

        # Check for degree qualification
        degrees = ['bachelor', 'master', 'phd', 'b.s', 'b.a', 'm.s', 'm.a', 'm.b.a', 'diploma']
        if any(degree in edu_content.lower() for degree in degrees):
            score += 20.0

        # Check for institution name
        if len(edu_content) > 50:
            score += 10.0

        # Check for GPA or honors
        if any(kw in edu_content.lower() for kw in ['gpa', 'honors', 'distinction', 'dean']):
            score += 10.0

        # Check for relevant coursework
        if any(kw in edu_content.lower() for kw in ['coursework', 'courses', 'modules', 'subjects']):
            score += 10.0

        # Check for graduation year/expected graduation
        year_pattern = r'\b(20\d{2}|graduation|expected)\b'
        if re.search(year_pattern, edu_content, re.IGNORECASE):
            score += 10.0

        return min(100.0, score)

    def _analyze_skills_quality(self, content: str) -> List[str]:
        """Analyze quality issues in skills section."""
        issues = []

        if len(content) < 100:
            issues.append('Skills section is too brief - add more detailed skills')

        # Check if organized
        if ':' not in content:
            issues.append('Consider organizing skills by category (e.g., "Languages: Python, Java, ...")')

        # Check for soft skills
        soft_skills_present = any(kw in content.lower() for kw in ['leadership', 'communication', 'teamwork'])
        if not soft_skills_present:
            issues.append('Consider adding soft skills alongside technical skills')

        return issues

    def _analyze_experience_quality(self, content: str) -> List[str]:
        """Analyze quality issues in experience section."""
        issues = []

        # Check for action verbs
        action_verbs = ['developed', 'led', 'managed', 'implemented', 'created']
        verb_count = sum(1 for verb in action_verbs if verb in content.lower())
        if verb_count < 2:
            issues.append('Use more action verbs (e.g., "developed", "led", "managed") to describe achievements')

        # Check for quantifiable metrics
        if not re.search(r'\d+\s*%', content):
            issues.append('Include quantifiable metrics (e.g., "increased by 25%") for better impact')

        # Check for job titles
        if not any(title in content.lower() for title in ['engineer', 'developer', 'manager', 'analyst']):
            issues.append('Clearly mention job titles for each position')

        return issues

    def _analyze_projects_quality(self, content: str) -> List[str]:
        """Analyze quality issues in projects section."""
        issues = []

        if len(content) < 100:
            issues.append('Projects section is too brief - describe each project in more detail')

        if not re.search(r'(?:github|link|website|repo)', content, re.IGNORECASE):
            issues.append('Consider adding links to project repositories (GitHub, etc.)')

        if not any(tech in content.lower() for tech in ['python', 'javascript', 'java', 'database']):
            issues.append('Mention specific technologies used in each project')

        return issues

    def _analyze_education_quality(self, content: str) -> List[str]:
        """Analyze quality issues in education section."""
        issues = []

        if not any(degree in content.lower() for degree in ['bachelor', 'master', 'phd']):
            issues.append('Clearly mention your degree/qualification')

        if not any(year in content for year in [str(y) for y in range(2015, 2026)]):
            issues.append('Include graduation year or expected graduation date')

        if len(content) < 50:
            issues.append('Add more details about your education (institution, GPA, relevant coursework)')

        return issues
