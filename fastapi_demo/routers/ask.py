from fastapi import APIRouter

from models.ask import AskIn, AskOut
from services.ask_service import ask_deepseek

router = APIRouter()


@router.post("/ask", response_model=AskOut)
async def ask_ai(data: AskIn):
    return {"answer": await ask_deepseek(data.question)}