from fastapi import APIRouter, Depends, HTTPException

from core.deps import get_current_user
from models.chat import ChatIn, ChatOut
from services.chat_service import QuestionTooLongError, SessionNotFoundError, chat

router = APIRouter()


@router.post("/chat", response_model=ChatOut)
async def chat_endpoint(data: ChatIn, username: str = Depends(get_current_user)):
    try:
        return await chat(data.session_id, data.question)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="会话不存在")
    except QuestionTooLongError as e:
        raise HTTPException(status_code=413, detail=f"问题太长（{e.args[0]} 字），请拆分后再问")
