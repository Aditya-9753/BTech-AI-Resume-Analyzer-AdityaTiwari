"""
Enhanced Keyword Analysis Module
Provides advanced keyword extraction with frequency analysis, ranking, and missing keyword detection.
"""

import re
from collections import Counter
from typing import List, Dict, Tuple, Set
from config.logger import logger

# NLTK stopwords (comprehensive list)
ENHANCED_STOPWORDS = {
    # Common words
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
    'by', 'from', 'as', 'is', 'was', 'are', 'be', 'been', 'being', 'have', 'has',
    'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
    'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it',
    'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how', 'all',
    'each', 'every', 'both', 'few', 'more', 'most', 'some', 'such', 'no', 'nor',
    'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just', 'after',
    'before', 'through', 'during', 'between', 'about', 'out', 'while', 'if', 'then',
    'my', 'his', 'her', 'your', 'our', 'their', 'me', 'him', 'us', 'them', 'myself',
    'yourself', 'himself', 'herself', 'itself', 'ourselves', 'yourselves', 'themselves',
    
    # Resume-specific stop words
    'experience', 'skills', 'education', 'work', 'job', 'position', 'company',
    'organization', 'team', 'project', 'projects', 'responsibility', 'responsibilities',
    'duty', 'duties', 'achievement', 'achievements', 'accomplishment', 'accomplishments',
    'qualification', 'qualifications', 'background', 'profile', 'summary', 'objective',
    'goal', 'goals', 'etc', 'year', 'years', 'month', 'months', 'day', 'days',
    'currently', 'currently working', 'worked', 'working', 'worked on', 'manage',
    'managed', 'responsible', 'responsibilities', 'include', 'includes', 'involved',
    'including', 'such as', 'various', 'different', 'multiple',
}

# Weak word patterns - words that should be replaced with stronger alternatives
WEAK_WORD_PATTERNS = {
    # Vague responsibility words
    'responsible for': ['led', 'owned', 'managed', 'spearheaded', 'directed'],
    'worked on': ['developed', 'built', 'created', 'engineered', 'architected'],
    'involved in': ['contributed to', 'drove', 'orchestrated', 'championed', 'executed'],
    'helped': ['enabled', 'empowered', 'facilitated', 'championed', 'accelerated'],
    'used': ['leveraged', 'utilized', 'implemented', 'deployed', 'applied'],
    'good': ['excellent', 'outstanding', 'exceptional', 'proficient', 'expert'],
    'bad': ['challenging', 'problematic', 'inefficient', 'suboptimal'],
    'hardworking': ['dedicated', 'committed', 'focused', 'driven', 'motivated'],
    'know': ['proficient in', 'expert in', 'skilled in', 'experienced with', 'mastered'],
    'learned': ['acquired', 'mastered', 'gained expertise in', 'developed proficiency'],
}


class EnhancedKeywordAnalyzer:
    """Advanced keyword analysis with frequency, ranking, and missing keywords."""

    def __init__(self):
        """Initialize the enhanced keyword analyzer."""
        self.stopwords = ENHANCED_STOPWORDS
        self.weak_words = WEAK_WORD_PATTERNS
        self.skill_database = self._load_skill_database()

    def _load_skill_database(self) -> Dict[str, List[str]]:
        """Load comprehensive skill database."""
        return {
            'programming_languages': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust',
                'php', 'ruby', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'bash'
            ],
            'web_frameworks': [
                'react', 'vue', 'angular', 'django', 'flask', 'fastapi', 'spring',
                'express', 'nodejs', 'laravel', 'asp.net', 'rails', 'ember'
            ],
            'databases': [
                'mongodb', 'mysql', 'postgresql', 'redis', 'elasticsearch', 'oracle',
                'sql server', 'cassandra', 'dynamodb', 'firebase', 'couchdb'
            ],
            'cloud_devops': [
                'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'ci/cd',
                'terraform', 'ansible', 'cloudformation', 'serverless'
            ],
            'data_science': [
                'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras',
                'matplotlib', 'seaborn', 'tableau', 'power bi', 'spark', 'hadoop'
            ],
            'soft_skills': [
                'leadership', 'communication', 'teamwork', 'problem solving',
                'critical thinking', 'time management', 'adaptability', 'mentoring'
            ]
        }

    def extract_and_analyze_keywords(self, text: str, max_keywords: int = 50) -> Dict:
        """
        Extract keywords and return detailed analysis with frequency.

        Args:
            text: Resume text
            max_keywords: Maximum keywords to extract

        Returns:
            Dict with keywords, frequencies, and top keywords
        """
        if not text or not text.strip():
            return {
                'top_keywords': [],
                'keyword_frequencies': {},
                'total_unique_keywords': 0,
                'technical_keywords': [],
                'soft_skills': []
            }

        try:
            # Clean and tokenize
            cleaned_text = self._clean_text(text)
            words = self._tokenize(cleaned_text)

            # Filter out stopwords
            keywords = [w for w in words if w.lower() not in self.stopwords and len(w) > 2]

            # Extract specific categories
            technical_kw = self._extract_technical_keywords(cleaned_text)
            soft_skills = self._extract_soft_skills(cleaned_text)

            # Calculate frequencies
            keyword_freq = Counter(keywords)
            top_keywords = [kw for kw, _ in keyword_freq.most_common(max_keywords)]

            return {
                'top_keywords': top_keywords,
                'keyword_frequencies': dict(keyword_freq.most_common(max_keywords)),
                'total_unique_keywords': len(set(keywords)),
                'technical_keywords': technical_kw,
                'soft_skills': soft_skills
            }

        except Exception as e:
            logger.error(f"Error in keyword analysis: {str(e)}")
            return {
                'top_keywords': [],
                'keyword_frequencies': {},
                'total_unique_keywords': 0,
                'technical_keywords': [],
                'soft_skills': []
            }

    def find_missing_keywords(self, resume_text: str, job_profile: Dict = None) -> Dict:
        """
        Identify missing important keywords based on job profile or skill database.

        Args:
            resume_text: Resume text
            job_profile: Optional job profile with required_skills

        Returns:
            Dict with missing keywords, missing percentages, and recommendations
        """
        resume_text_lower = resume_text.lower()
        
        # Determine required skills
        if job_profile and 'required_skills' in job_profile:
            required_skills = [s.lower() for s in job_profile['required_skills']]
        else:
            # Use top skills from skill database as default
            required_skills = []
            for category_skills in self.skill_database.values():
                required_skills.extend([s.lower() for s in category_skills[:10]])

        # Find missing skills
        missing_keywords = []
        found_keywords = []

        for skill in required_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, resume_text_lower):
                found_keywords.append(skill)
            else:
                missing_keywords.append(skill)

        # Calculate presence percentage
        total_required = len(required_skills) if required_skills else 1
        presence_percentage = (len(found_keywords) / total_required * 100) if total_required > 0 else 0

        return {
            'missing_keywords': missing_keywords,
            'found_keywords': found_keywords,
            'presence_percentage': round(presence_percentage, 1),
            'total_required': total_required,
            'total_found': len(found_keywords),
            'top_missing': missing_keywords[:10]  # Top 10 missing
        }

    def detect_weak_words(self, text: str) -> List[Dict]:
        """
        Detect weak or vague words in resume and suggest replacements.

        Args:
            text: Resume text

        Returns:
            List of weak words found with suggestions
        """
        weak_words_found = []
        text_lower = text.lower()

        for weak_pattern, strong_replacements in self.weak_words.items():
            pattern = r'\b' + re.escape(weak_pattern) + r'\b'
            matches = re.finditer(pattern, text_lower)
            
            for match in matches:
                weak_words_found.append({
                    'weak_word': weak_pattern,
                    'position': match.start(),
                    'suggestions': strong_replacements,
                    'best_suggestion': strong_replacements[0]
                })

        # Sort by position
        weak_words_found.sort(key=lambda x: x['position'])

        return weak_words_found

    def extract_action_verbs(self, text: str) -> List[Tuple[str, int]]:
        """
        Extract action verbs from resume and count frequency.

        Args:
            text: Resume text

        Returns:
            List of (verb, frequency) tuples
        """
        action_verbs = [
            'developed', 'built', 'created', 'engineered', 'designed', 'launched',
            'led', 'managed', 'directed', 'orchestrated', 'spearheaded', 'drove',
            'improved', 'optimized', 'enhanced', 'accelerated', 'increased', 'reduced',
            'achieved', 'delivered', 'implemented', 'deployed', 'executed', 'established',
            'expanded', 'scaled', 'transformed', 'revolutionized', 'pioneered', 'innovated',
            'mentored', 'coached', 'trained', 'empowered', 'collaborated', 'advocated'
        ]

        text_lower = text.lower()
        verb_frequencies = Counter()

        for verb in action_verbs:
            pattern = r'\b' + re.escape(verb) + r'\b'
            count = len(re.findall(pattern, text_lower))
            if count > 0:
                verb_frequencies[verb] = count

        return verb_frequencies.most_common(20)

    def identify_quantifiable_metrics(self, text: str) -> List[str]:
        """
        Identify quantifiable metrics (numbers, percentages) in resume.

        Args:
            text: Resume text

        Returns:
            List of metrics with context
        """
        metrics = []

        # Find percentages
        percentage_pattern = r'\b(\d+(?:\.\d+)?)\s*%'
        percentages = re.findall(percentage_pattern, text)
        for pct in percentages:
            metrics.append(f'{pct}%')

        # Find numbers followed by context words
        number_patterns = [
            (r'\b(\d+)\s*(?:users?|customers?|clients?)\b', 'users/customers'),
            (r'\b(\d+)\s*(?:team members?|developers?|employees?)\b', 'team members'),
            (r'\b(\d+)\s*[km]\b|(\d+)\s*(?:million|thousand)\b', 'scale'),
            (r'\b\$\s*(\d+[mk]?)\b', 'budget/revenue'),
            (r'\b(\d+)\s*(?:days?|weeks?|months?|years?)\b', 'duration'),
        ]

        for pattern, metric_type in number_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                number = match[0] if isinstance(match, tuple) else match
                if number:
                    metrics.append(f'{number} {metric_type}')

        return list(set(metrics))  # Remove duplicates

    def _clean_text(self, text: str) -> str:
        """Clean text for keyword analysis."""
        text = text.lower()
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        return text.split()

    def _extract_technical_keywords(self, text: str) -> List[str]:
        """Extract technical keywords from database."""
        technical = []
        for category, skills in self.skill_database.items():
            if category == 'soft_skills':
                continue
            for skill in skills:
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text, re.IGNORECASE):
                    technical.append(skill)
        return technical

    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extract soft skills from database."""
        soft = []
        for skill in self.skill_database.get('soft_skills', []):
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                soft.append(skill)
        return soft
