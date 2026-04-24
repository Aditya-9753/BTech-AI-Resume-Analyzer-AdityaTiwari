import difflib
import re
from typing import List, Dict, Any, Tuple
from collections import Counter
from config.logger import logger


class TextSimilarity:
    """Multiple text similarity calculation methods."""

    def __init__(self):
        """Initialize the similarity calculator."""
        pass

    def jaccard_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate Jaccard similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        if not text1 or not text2:
            return 0.0

        # Tokenize and create sets
        words1 = set(self._tokenize(text1))
        words2 = set(self._tokenize(text2))

        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))

        return intersection / union if union > 0 else 0.0

    def cosine_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts using TF.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        if not text1 or not text2:
            return 0.0

        # Create term frequency vectors
        words1 = self._tokenize(text1)
        words2 = self._tokenize(text2)

        # Get all unique words
        all_words = set(words1 + words2)

        # Create frequency vectors
        vector1 = [words1.count(word) for word in all_words]
        vector2 = [words2.count(word) for word in all_words]

        # Calculate cosine similarity
        dot_product = sum(a * b for a, b in zip(vector1, vector2))
        magnitude1 = sum(a * a for a in vector1) ** 0.5
        magnitude2 = sum(b * b for b in vector2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)

    def levenshtein_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate Levenshtein (edit distance) similarity.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        if not text1 or not text2:
            return 0.0

        # Use difflib for efficient calculation
        similarity = difflib.SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
        return similarity

    def ngram_similarity(self, text1: str, text2: str, n: int = 2) -> float:
        """
        Calculate n-gram similarity.

        Args:
            text1: First text
            text2: Second text
            n: N-gram size

        Returns:
            Similarity score (0-1)
        """
        if not text1 or not text2:
            return 0.0

        # Generate n-grams
        ngrams1 = self._generate_ngrams(text1, n)
        ngrams2 = self._generate_ngrams(text2, n)

        if not ngrams1 and not ngrams2:
            return 1.0 if text1 == text2 else 0.0

        # Calculate Jaccard similarity of n-grams
        intersection = len(set(ngrams1).intersection(set(ngrams2)))
        union = len(set(ngrams1).union(set(ngrams2)))

        return intersection / union if union > 0 else 0.0

    def combined_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """
        Calculate multiple similarity metrics.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Dictionary with various similarity scores
        """
        try:
            results = {
                'jaccard': self.jaccard_similarity(text1, text2),
                'cosine': self.cosine_similarity(text1, text2),
                'levenshtein': self.levenshtein_similarity(text1, text2),
                'bigram': self.ngram_similarity(text1, text2, 2),
                'trigram': self.ngram_similarity(text1, text2, 3),
            }

            # Calculate weighted average
            weights = {
                'jaccard': 0.2,
                'cosine': 0.3,
                'levenshtein': 0.2,
                'bigram': 0.15,
                'trigram': 0.15
            }

            weighted_avg = sum(results[metric] * weight for metric, weight in weights.items())

            results['weighted_average'] = weighted_avg
            results['final_score'] = weighted_avg * 100  # Convert to 0-100 scale

            return results

        except Exception as e:
            logger.error(f"Error calculating combined similarity: {str(e)}")
            return {
                'error': str(e),
                'jaccard': 0.0,
                'cosine': 0.0,
                'levenshtein': 0.0,
                'bigram': 0.0,
                'trigram': 0.0,
                'weighted_average': 0.0,
                'final_score': 0.0
            }

    def find_similar_phrases(
        self,
        query_phrase: str,
        text: str,
        threshold: float = 0.6
    ) -> List[Dict[str, Any]]:
        """
        Find phrases in text similar to query phrase.

        Args:
            query_phrase: Phrase to search for
            text: Text to search in
            threshold: Minimum similarity threshold

        Returns:
            List of similar phrases with scores
        """
        if not query_phrase or not text:
            return []

        # Split text into phrases (sentences or clauses)
        phrases = re.split(r'[.!?;:]', text)
        phrases = [p.strip() for p in phrases if p.strip()]

        similar_phrases = []

        for phrase in phrases:
            if len(phrase.split()) < 3:  # Skip very short phrases
                continue

            similarity = self.combined_similarity(query_phrase, phrase)['weighted_average']

            if similarity >= threshold:
                similar_phrases.append({
                    'phrase': phrase,
                    'similarity': similarity,
                    'score': similarity * 100
                })

        # Sort by similarity
        similar_phrases.sort(key=lambda x: x['similarity'], reverse=True)
        return similar_phrases

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        # Simple tokenization (can be enhanced with NLTK)
        words = re.findall(r'\b\w+\b', text.lower())
        # Remove very short words and common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        return [word for word in words if len(word) > 1 and word not in stop_words]

    def _generate_ngrams(self, text: str, n: int) -> List[str]:
        """Generate n-grams from text."""
        words = self._tokenize(text)
        ngrams = []

        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i + n])
            ngrams.append(ngram)

        return ngrams

    def get_similarity_report(self, text1: str, text2: str) -> Dict[str, Any]:
        """
        Generate a comprehensive similarity report.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Detailed similarity report
        """
        similarities = self.combined_similarity(text1, text2)

        # Determine similarity level
        final_score = similarities.get('final_score', 0)
        if final_score >= 80:
            level = "Very High"
        elif final_score >= 60:
            level = "High"
        elif final_score >= 40:
            level = "Medium"
        elif final_score >= 20:
            level = "Low"
        else:
            level = "Very Low"

        return {
            'similarity_scores': similarities,
            'similarity_level': level,
            'text1_length': len(text1),
            'text2_length': len(text2),
            'common_words': self._find_common_words(text1, text2),
            'unique_to_text1': self._find_unique_words(text1, text2),
            'unique_to_text2': self._find_unique_words(text2, text1)
        }

    def _find_common_words(self, text1: str, text2: str) -> List[str]:
        """Find words common to both texts."""
        words1 = set(self._tokenize(text1))
        words2 = set(self._tokenize(text2))
        return list(words1.intersection(words2))

    def _find_unique_words(self, text1: str, text2: str) -> List[str]:
        """Find words unique to text1."""
        words1 = set(self._tokenize(text1))
        words2 = set(self._tokenize(text2))
        return list(words1 - words2)


# Global instance
text_similarity = TextSimilarity()