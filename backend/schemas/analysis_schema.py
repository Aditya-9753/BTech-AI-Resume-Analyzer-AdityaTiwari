from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class AnalysisRequest(BaseModel):
    mode: str = Field(..., regex='^(normal|job-level)$')
    job_level: Optional[str] = None
    resume_text: Optional[str] = None

class AnalysisResponse(BaseModel):
    mode: str
    job_level: Optional[str]
    match_score: float
    score_breakdown: Dict
    graph_data: Dict
    missing_skills: List[str]
    ats_score: float
    selection_probability: float
    suggestions: List[str]
