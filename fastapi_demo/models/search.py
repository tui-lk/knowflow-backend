from pydantic import BaseModel, Field


class SearchIn(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=20)


class SearchHit(BaseModel):
    doc_id: int
    idx: int
    content: str
    score: float


class SearchOut(BaseModel):
    question: str
    hits: list[SearchHit]