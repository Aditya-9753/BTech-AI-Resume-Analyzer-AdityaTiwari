from pydantic import BaseModel
from typing import Optional, Any, Dict


class AIRequest(BaseModel):
    analysis_id: Optional[str] = None
    resume_text: Optional[str] = None
    analysis: Optional[Dict[str, Any]] = None


class BulkRankResponseItem(BaseModel):
    filename: str
    overall_score: float
    semantic_score: float
    skill_overlap: float
    experience_score: float
    education_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    message: Optional[str] = None
