from pydantic import BaseModel
from typing import Optional

class IngestResponse(BaseModel):
    job_id: str
    status: str
    message: str

class StatusResponse(BaseModel):
    job_id: str
    status: str
    num_chunks: Optional[int] = None
    error: Optional[str] = None

class ScoredChunk(BaseModel):
    id: str | int
    text: str
    score: float
