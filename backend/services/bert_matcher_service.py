import re
from functools import lru_cache
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer, util
from config.settings import settings
from config.logger import logger


class BertMatcher:
    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.SENTENCE_TRANSFORMER_MODEL
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f'Loaded BERT matcher model: {self.model_name}')
        except Exception as exc:
            logger.error(f'Failed to load BERT matcher model {self.model_name}: {exc}')
            raise

        self._encode_cached = lru_cache(maxsize=256)(self._encode_text)

    def _encode_text(self, text: str):
        return self.model.encode(text, convert_to_tensor=True)

    def _encode(self, text: str):
        if not text:
            return None
        return self._encode_cached(text)

    def similarity_score(self, text_a: str, text_b: str) -> float:
        if not text_a or not text_b:
            return 0.0

        emb_a = self._encode(text_a)
        emb_b = self._encode(text_b)

        if emb_a is None or emb_b is None:
            return 0.0

        score = util.pytorch_cos_sim(emb_a, emb_b).item()
        return min(max(score * 100, 0.0), 100.0)

    def _split_sections(self, text: str) -> List[str]:
        headings = re.split(r'(?i)\b(experience|education|skills|projects|summary|work experience)\b', text)
        chunks = [chunk.strip() for chunk in headings if chunk and len(chunk.strip()) > 20]
        return chunks[:8]

    def compute_enhanced_match_score(
        self,
        resume_text: str,
        job_text: str,
        resume_skills: Optional[List[str]] = None,
        required_skills: Optional[List[str]] = None,
    ) -> float:
        base_similarity = self.similarity_score(resume_text, job_text)
        resume_skills = resume_skills or []
        required_skills = required_skills or []

        skill_scores = []
        for skill in required_skills:
            if skill:
                skill_scores.append(self.similarity_score(skill, resume_text))

        average_skill_score = sum(skill_scores) / max(1, len(skill_scores)) if skill_scores else 0.0
        section_texts = self._split_sections(resume_text)
        section_scores = [self.similarity_score(job_text, section) for section in section_texts]
        average_section_score = sum(section_scores) / max(1, len(section_scores)) if section_scores else 0.0

        combined = (
            base_similarity * 0.50
            + average_skill_score * 0.30
            + average_section_score * 0.20
        )
        return min(max(combined, 0.0), 100.0)
