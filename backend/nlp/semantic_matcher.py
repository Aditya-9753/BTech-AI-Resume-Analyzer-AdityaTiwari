from sentence_transformers import SentenceTransformer, util
import numpy as np
from typing import List, Tuple, Optional, Dict, Any
from config.logger import logger
from config.settings import settings


class SemanticMatcher:
    """Advanced semantic matching using transformer models."""

    def __init__(self, model_name: Optional[str] = None):
        """Initialize the semantic matcher."""
        self.model_name = model_name or settings.SENTENCE_TRANSFORMER_MODEL

        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded semantic model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_name}: {str(e)}")
            # Fallback to a smaller model
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Loaded fallback model: all-MiniLM-L6-v2")
            except Exception as e2:
                logger.error(f"Failed to load fallback model: {str(e2)}")
                raise

    def similarity_score(self, text_a: str, text_b: str) -> float:
        """
        Calculate semantic similarity between two texts.

        Args:
            text_a: First text
            text_b: Second text

        Returns:
            Similarity score (0-100)
        """
        if not text_a or not text_b:
            return 0.0

        if text_a.strip() == text_b.strip():
            return 100.0

        try:
            # Encode texts
            emb1 = self.model.encode(text_a, convert_to_tensor=True)
            emb2 = self.model.encode(text_b, convert_to_tensor=True)

            # Calculate cosine similarity
            score = util.pytorch_cos_sim(emb1, emb2).item()

            # Convert to 0-100 scale
            return min(max(score * 100, 0.0), 100.0)

        except Exception as e:
            logger.error(f"Error calculating similarity: {str(e)}")
            return 0.0

    def batch_similarity(self, query_text: str, candidate_texts: List[str]) -> List[Tuple[str, float]]:
        """
        Calculate similarity between query text and multiple candidates.

        Args:
            query_text: Query text
            candidate_texts: List of candidate texts

        Returns:
            List of (text, score) tuples sorted by score descending
        """
        if not query_text or not candidate_texts:
            return []

        try:
            # Encode all texts at once for efficiency
            all_texts = [query_text] + candidate_texts
            embeddings = self.model.encode(all_texts, convert_to_tensor=True)

            # Calculate similarities
            query_emb = embeddings[0]
            candidate_embs = embeddings[1:]

            similarities = util.pytorch_cos_sim(query_emb, candidate_embs)

            # Create results
            results = []
            for i, score in enumerate(similarities[0]):
                results.append((candidate_texts[i], float(score * 100)))

            # Sort by score descending
            results.sort(key=lambda x: x[1], reverse=True)
            return results

        except Exception as e:
            logger.error(f"Error in batch similarity: {str(e)}")
            return [(text, 0.0) for text in candidate_texts]

    def find_best_matches(
        self,
        query_text: str,
        candidate_texts: List[str],
        top_k: int = 5,
        threshold: float = 30.0
    ) -> List[Dict[str, Any]]:
        """
        Find best matching texts above threshold.

        Args:
            query_text: Query text
            candidate_texts: List of candidate texts
            top_k: Maximum number of results
            threshold: Minimum similarity score

        Returns:
            List of match dictionaries
        """
        similarities = self.batch_similarity(query_text, candidate_texts)

        matches = []
        for text, score in similarities[:top_k]:
            if score >= threshold:
                matches.append({
                    'text': text,
                    'similarity_score': score,
                    'confidence': self._calculate_confidence(score)
                })

        return matches

    def _calculate_confidence(self, score: float) -> str:
        """Calculate confidence level from score."""
        if score >= 80:
            return "very_high"
        elif score >= 60:
            return "high"
        elif score >= 40:
            return "medium"
        elif score >= 20:
            return "low"
        else:
            return "very_low"

    def compare_job_requirements(
        self,
        resume_text: str,
        job_requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Compare resume against job requirements using semantic matching.

        Args:
            resume_text: Resume text
            job_requirements: Job requirements dictionary

        Returns:
            Comparison results
        """
        results = {
            'overall_similarity': 0.0,
            'skill_matches': [],
            'requirement_matches': [],
            'gaps': []
        }

        try:
            # Compare overall job description
            if 'description' in job_requirements:
                overall_score = self.similarity_score(resume_text, job_requirements['description'])
                results['overall_similarity'] = overall_score

            # Compare required skills
            if 'required_skills' in job_requirements:
                skill_matches = []
                for skill in job_requirements['required_skills']:
                    # Find best matching parts of resume for this skill
                    matches = self.find_best_matches(
                        skill,
                        self._split_resume_into_chunks(resume_text),
                        top_k=1,
                        threshold=20.0
                    )

                    if matches:
                        skill_matches.append({
                            'skill': skill,
                            'best_match': matches[0]['text'],
                            'similarity': matches[0]['similarity_score'],
                            'confidence': matches[0]['confidence']
                        })
                    else:
                        results['gaps'].append(skill)

                results['skill_matches'] = skill_matches

            # Compare responsibilities
            if 'responsibilities' in job_requirements:
                resp_matches = []
                for resp in job_requirements['responsibilities']:
                    matches = self.find_best_matches(
                        resp,
                        self._split_resume_into_chunks(resume_text),
                        top_k=1,
                        threshold=25.0
                    )

                    if matches:
                        resp_matches.append({
                            'responsibility': resp,
                            'best_match': matches[0]['text'],
                            'similarity': matches[0]['similarity_score']
                        })

                results['requirement_matches'] = resp_matches

        except Exception as e:
            logger.error(f"Error comparing job requirements: {str(e)}")

        return results

    def _split_resume_into_chunks(self, text: str, chunk_size: int = 100) -> List[str]:
        """Split resume text into meaningful chunks."""
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size // 2):  # Overlapping chunks
            chunk = ' '.join(words[i:i + chunk_size])
            if len(chunk) > 20:  # Minimum chunk length
                chunks.append(chunk)

        return chunks

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        return {
            'model_name': self.model_name,
            'max_seq_length': getattr(self.model, 'max_seq_length', 'unknown'),
            'embedding_dimension': self.model.get_sentence_embedding_dimension(),
            'device': str(self.model.device)
        }


# Global instance
semantic_matcher = SemanticMatcher()
