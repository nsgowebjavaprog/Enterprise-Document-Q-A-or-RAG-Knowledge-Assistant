from pydantic import BaseModel
from typing import List, Optional


class QueryRequest(BaseModel):
    question: str


class SourceChunk(BaseModel):
    content: str
    source: str
    page: Optional[int] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
    chat_id: int
    latency_ms: float


class FeedbackRequest(BaseModel):
    chat_id: int
    rating: int
    comment: Optional[str] = None


class DocumentOut(BaseModel):
    id: int
    filename: str
    num_chunks: int

    class Config:
        from_attributes = True
