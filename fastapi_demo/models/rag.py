from pydantic import BaseModel, Field


class RagIn(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)


class SourceOut(BaseModel):
    doc_id: int
    idx: int
    score: float
    content: str


class RagOut(BaseModel):
    answer: str
    sources: list[SourceOut]
    cached: bool = False