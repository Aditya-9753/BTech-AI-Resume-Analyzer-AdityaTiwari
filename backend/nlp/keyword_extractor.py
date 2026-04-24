import re
import spacy
from typing import List, Set, Dict, Tuple
from collections import Counter
from config.logger import logger
from config.settings import settings


class KeywordExtractor:
    """Advanced keyword extraction using NLP techniques."""

    def __init__(self):
        """Initialize the keyword extractor."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found, installing...")
            import subprocess
            subprocess.check_call(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")

        # Expanded skill database
        self.skill_database = self._load_skill_database()

        # Stop words for filtering
        self.stop_words = set(self.nlp.Defaults.stop_words)

        # Custom stop words for resumes
        self.custom_stop_words = {
            'experience', 'skills', 'education', 'work', 'job', 'position',
            'company', 'organization', 'team', 'project', 'responsibilities',
            'duties', 'achievements', 'accomplishments', 'qualification',
            'background', 'profile', 'summary', 'objective', 'goal'
        }
        self.stop_words.update(self.custom_stop_words)

    def _load_skill_database(self) -> Dict[str, List[str]]:
        """Load comprehensive skill database."""
        return {
            'programming_languages': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#',
                'golang', 'rust', 'php', 'ruby', 'swift', 'kotlin', 'scala',
                'r', 'matlab', 'perl', 'bash', 'powershell'
            ],
            'web_technologies': [
                'html', 'css', 'sass', 'less', 'bootstrap', 'tailwind',
                'react', 'vue', 'angular', 'jquery', 'nodejs', 'express',
                'django', 'flask', 'spring', 'laravel', 'asp.net'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
                'oracle', 'sql server', 'sqlite', 'cassandra', 'dynamodb',
                'firebase', 'couchdb'
            ],
            'cloud_platforms': [
                'aws', 'azure', 'gcp', 'heroku', 'digitalocean', 'linode',
                'cloudflare', 'vercel', 'netlify'
            ],
            'devops_tools': [
                'docker', 'kubernetes', 'jenkins', 'gitlab ci', 'github actions',
                'terraform', 'ansible', 'puppet', 'chef', 'prometheus',
                'grafana', 'elk stack', 'nginx', 'apache'
            ],
            'version_control': [
                'git', 'svn', 'mercurial', 'github', 'gitlab', 'bitbucket'
            ],
            'testing_frameworks': [
                'junit', 'pytest', 'jest', 'mocha', 'selenium', 'cypress',
                'postman', 'soapui', 'testng', 'cucumber'
            ],
            'data_science': [
                'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch',
                'keras', 'jupyter', 'matplotlib', 'seaborn', 'tableau',
                'power bi', 'apache spark', 'hadoop'
            ],
            'soft_skills': [
                'leadership', 'communication', 'teamwork', 'problem solving',
                'critical thinking', 'time management', 'adaptability',
                'creativity', 'emotional intelligence', 'mentoring'
            ],
            'methodologies': [
                'agile', 'scrum', 'kanban', 'waterfall', 'tdd', 'bdd',
                'continuous integration', 'continuous deployment', 'devops'
            ]
        }

    def extract_keywords(self, text: str, max_keywords: int = 50) -> List[str]:
        """
        Extract keywords from text using multiple techniques.

        Args:
            text: Input text to extract keywords from
            max_keywords: Maximum number of keywords to return

        Returns:
            List of extracted keywords
        """
        if not text or not text.strip():
            return []

        try:
            # Preprocess text
            cleaned_text = self._preprocess_text(text)

            # Extract skills using pattern matching
            skill_keywords = self._extract_skill_keywords(cleaned_text)

            # Extract keywords using NLP
            nlp_keywords = self._extract_nlp_keywords(cleaned_text, max_keywords // 2)

            # Combine and deduplicate
            all_keywords = list(set(skill_keywords + nlp_keywords))

            # Score and rank keywords
            scored_keywords = self._score_keywords(all_keywords, cleaned_text)

            # Return top keywords
            return [kw for kw, score in scored_keywords[:max_keywords]]

        except Exception as e:
            logger.error(f"Error extracting keywords: {str(e)}")
            return []

    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for keyword extraction."""
        # Convert to lowercase
        text = text.lower()

        # Remove special characters but keep spaces and alphanumeric
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def _extract_skill_keywords(self, text: str) -> List[str]:
        """Extract skills using pattern matching against skill database."""
        found_skills = []

        for category, skills in self.skill_database.items():
            for skill in skills:
                # Use word boundaries for exact matching
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text, re.IGNORECASE):
                    found_skills.append(skill.lower())

        return found_skills

    def _extract_nlp_keywords(self, text: str, max_keywords: int) -> List[str]:
        """Extract keywords using spaCy NLP."""
        doc = self.nlp(text)

        keywords = []

        # Extract noun phrases
        for chunk in doc.noun_chunks:
            if self._is_valid_keyword(chunk.text):
                keywords.append(chunk.text.lower())

        # Extract named entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'GPE', 'LANGUAGE'] and self._is_valid_keyword(ent.text):
                keywords.append(ent.text.lower())

        # Extract important words (nouns, proper nouns, adjectives)
        for token in doc:
            if (token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and
                self._is_valid_keyword(token.text) and
                len(token.text) > 2):
                keywords.append(token.lemma_.lower())

        # Remove duplicates and return top keywords
        keyword_counts = Counter(keywords)
        return [kw for kw, count in keyword_counts.most_common(max_keywords)]

    def _is_valid_keyword(self, keyword: str) -> bool:
        """Check if a keyword is valid."""
        if not keyword or len(keyword.strip()) < 2:
            return False

        # Check if it's a stop word
        if keyword.lower() in self.stop_words:
            return False

        # Check if it's too generic
        generic_words = {'work', 'time', 'day', 'year', 'month', 'week', 'hour'}
        if keyword.lower() in generic_words:
            return False

        # Check if it contains only numbers
        if keyword.isdigit():
            return False

        return True

    def _score_keywords(self, keywords: List[str], text: str) -> List[Tuple[str, float]]:
        """Score keywords based on relevance and frequency."""
        scored_keywords = []

        for keyword in keywords:
            score = 0.0

            # Frequency score
            frequency = text.count(keyword.lower())
            score += min(frequency * 0.5, 5.0)  # Cap at 5 points

            # Length score (prefer meaningful keywords)
            length = len(keyword.split())
            if length == 1:
                score += 1.0  # Single words
            elif length == 2:
                score += 2.0  # Two-word phrases
            else:
                score += 1.5  # Longer phrases

            # Position score (keywords at beginning are more important)
            first_occurrence = text.find(keyword.lower())
            if first_occurrence < len(text) * 0.1:  # In first 10%
                score += 1.0

            # Technical score (boost technical keywords)
            if any(keyword in skills for skills in self.skill_database.values() for skill in skills):
                score += 2.0

            scored_keywords.append((keyword, score))

        # Sort by score descending
        return sorted(scored_keywords, key=lambda x: x[1], reverse=True)

    def extract_technical_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract technical skills categorized by type."""
        if not text:
            return {}

        cleaned_text = self._preprocess_text(text)
        skills_by_category = {}

        for category, skill_list in self.skill_database.items():
            found_skills = []
            for skill in skill_list:
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, cleaned_text, re.IGNORECASE):
                    found_skills.append(skill)

            if found_skills:
                skills_by_category[category] = found_skills

        return skills_by_category


# Global instance
keyword_extractor = KeywordExtractor()