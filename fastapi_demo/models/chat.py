from pydantic import BaseModel, Field


class ChatIn(BaseModel):
    session_id: int | None = None
    question: str = Field(min_length=1, max_length=500)


class ChatOut(BaseModel):
    session_id: int
    answer: str