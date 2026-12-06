from fastapi import APIRouter, HTTPException

from models.chat import ChatIn, ChatOut
from services.chat_service import SessionNotFoundError, chat

router = APIRouter()


@router.post("/chat", response_model=ChatOut)
def chat_endpoint(data: ChatIn):
    try:
        return chat(data.session_id, data.question)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="会话不存在")