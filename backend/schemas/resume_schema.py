from pydantic import BaseModel
from typing import Optional

class ResumeUploadRequest(BaseModel):
    mode: str
    job_level: Optional[str] = None
