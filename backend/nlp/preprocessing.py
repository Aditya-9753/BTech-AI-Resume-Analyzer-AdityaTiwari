import re
import unicodedata
from typing import List, Set
from config.logger import logger


class TextPreprocessor:
    """Advanced text preprocessing for resume analysis."""

    def __init__(self):
        """Initialize the text preprocessor."""
        # Common resume sections to identify
        self.section_headers = {
            'experience', 'work experience', 'professional experience',
            'education', 'academic background', 'qualifications',
            'skills', 'technical skills', 'competencies',
            'projects', 'personal projects', 'key projects',
            'certifications', 'certificates', 'licenses',
            'achievements', 'accomplishments', 'awards',
            'summary', 'professional summary', 'objective',
            'contact', 'contact information', 'personal details'
        }

        # Noise patterns to remove
        self.noise_patterns = [
            r'\b(page\s*\d+)\b',  # Page numbers
            r'\b(\d{1,2}/\d{1,2}/\d{2,4})\b',  # Dates
            r'\b(\d{3}[-.]?\d{3}[-.]?\d{4})\b',  # Phone numbers
            r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',  # Emails
            r'https?://\S+',  # URLs
            r'\b(linkedin|github|twitter|facebook)\s*:\s*\S+',  # Social links
        ]

    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text for analysis.

        Args:
            text: Raw text to clean

        Returns:
            Cleaned and normalized text
        """
        if not text:
            return ""

        try:
            # Unicode normalization
            text = unicodedata.normalize('NFKD', text)

            # Convert to lowercase for consistent processing
            text = text.lower()

            # Remove noise patterns
            for pattern in self.noise_patterns:
                text = re.sub(pattern, '', text, flags=re.IGNORECASE)

            # Remove special characters but keep spaces, letters, numbers, and basic punctuation
            text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)

            # Normalize whitespace
            text = re.sub(r'\s+', ' ', text)

            # Remove extra whitespace around punctuation
            text = re.sub(r'\s*([.,;:!?])\s*', r'\1 ', text)

            return text.strip()

        except Exception as e:
            logger.error(f"Error cleaning text: {str(e)}")
            return text

    def extract_sections(self, text: str) -> dict:
        """
        Extract different sections from resume text.

        Args:
            text: Resume text

        Returns:
            Dictionary with section names as keys and content as values
        """
        if not text:
            return {}

        sections = {}
        lines = text.split('\n')

        current_section = "general"
        current_content = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if line is a section header
            line_lower = line.lower()
            is_header = False

            for header in self.section_headers:
                if header in line_lower and len(line.split()) <= 5:  # Reasonable header length
                    is_header = True
                    break

            if is_header:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()

                # Start new section
                current_section = line_lower.title()
                current_content = []
            else:
                current_content.append(line)

        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()

        return sections

    def tokenize_sentences(self, text: str) -> List[str]:
        """
        Tokenize text into sentences.

        Args:
            text: Input text

        Returns:
            List of sentences
        """
        if not text:
            return []

        # Simple sentence splitting (can be enhanced with NLTK)
        sentences = re.split(r'[.!?]+', text)

        # Clean and filter sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Minimum sentence length
                cleaned_sentences.append(sentence)

        return cleaned_sentences

    def remove_duplicates(self, text: str) -> str:
        """
        Remove duplicate sentences and phrases.

        Args:
            text: Input text

        Returns:
            Text with duplicates removed
        """
        if not text:
            return ""

        sentences = self.tokenize_sentences(text)
        seen_sentences = set()
        unique_sentences = []

        for sentence in sentences:
            # Create a normalized version for comparison
            normalized = re.sub(r'\s+', ' ', sentence.lower().strip())

            if normalized not in seen_sentences and len(normalized) > 10:
                seen_sentences.add(normalized)
                unique_sentences.append(sentence)

        return '. '.join(unique_sentences)

    def extract_key_phrases(self, text: str, max_phrases: int = 20) -> List[str]:
        """
        Extract key phrases from text.

        Args:
            text: Input text
            max_phrases: Maximum number of phrases to extract

        Returns:
            List of key phrases
        """
        if not text:
            return []

        # Simple key phrase extraction (can be enhanced with NLP)
        words = re.findall(r'\b\w+\b', text.lower())

        # Find common bigrams and trigrams
        phrases = []

        # Bigrams
        for i in range(len(words) - 1):
            if len(words[i]) > 2 and len(words[i + 1]) > 2:
                phrase = f"{words[i]} {words[i + 1]}"
                if phrase not in phrases:
                    phrases.append(phrase)

        # Trigrams
        for i in range(len(words) - 2):
            if all(len(words[i + j]) > 2 for j in range(3)):
                phrase = f"{words[i]} {words[i + 1]} {words[i + 2]}"
                if phrase not in phrases:
                    phrases.append(phrase)

        # Filter and rank phrases
        filtered_phrases = []
        stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'an', 'a'}

        for phrase in phrases:
            words_in_phrase = phrase.split()
            # Skip if contains too many stop words or too short
            if (len(words_in_phrase) >= 2 and
                sum(1 for w in words_in_phrase if w in stop_words) <= len(words_in_phrase) // 2):
                filtered_phrases.append(phrase)

        # Return top phrases by frequency
        phrase_counts = {}
        for phrase in filtered_phrases:
            phrase_counts[phrase] = text.lower().count(phrase)

        sorted_phrases = sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True)
        return [phrase for phrase, count in sorted_phrases[:max_phrases]]

    def get_text_statistics(self, text: str) -> dict:
        """
        Get basic statistics about the text.

        Args:
            text: Input text

        Returns:
            Dictionary with text statistics
        """
        if not text:
            return {
                'word_count': 0,
                'sentence_count': 0,
                'character_count': 0,
                'average_word_length': 0,
                'sections_found': 0
            }

        words = re.findall(r'\b\w+\b', text)
        sentences = self.tokenize_sentences(text)
        sections = self.extract_sections(text)

        return {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'character_count': len(text),
            'average_word_length': sum(len(word) for word in words) / len(words) if words else 0,
            'sections_found': len(sections),
            'section_names': list(sections.keys())
        }


# Global instance
text_preprocessor = TextPreprocessor()
