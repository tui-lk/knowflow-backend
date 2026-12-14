from fastapi import APIRouter, Depends

from core.deps import get_current_user
from models.ask import AskIn, AskOut
from services.ask_service import ask_deepseek

router = APIRouter()


@router.post("/ask", response_model=AskOut)
async def ask_ai(data: AskIn, username: str = Depends(get_current_user)):
    return {"answer": await ask_deepseek(data.question)}