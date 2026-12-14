from datetime import datetime

from pydantic import BaseModel, Field


class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    source: str | None = Field(default=None, max_length=500)
    file_type: str | None = Field(default=None, max_length=20)


class DocumentOut(BaseModel):
    id: int
    title: str
    status: str
    created_at: datetime

class ChunkOut(BaseModel):
    doc_id: int
    count: int

class EmbedOut(BaseModel):
    doc_id: int
    count: int
    dim: int


class TaskOut(BaseModel):
    doc_id: int
    task_id: str
    status: str


class TaskStatusOut(BaseModel):
    task_id: str
    state: str
    result: dict | None = None