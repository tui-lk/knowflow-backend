from fastapi import APIRouter, Depends

from core.deps import get_current_user
from models.rag import RagIn, RagOut
from services.rag_service import rag_answer

router = APIRouter()


@router.post("/rag/ask", response_model=RagOut)
async def rag_ask(data: RagIn, username: str = Depends(get_current_user)):
    return await rag_answer(data.question, data.top_k)