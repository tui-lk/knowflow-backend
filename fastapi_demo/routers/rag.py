from fastapi import APIRouter

from models.rag import RagIn, RagOut
from services.rag_service import rag_answer

router = APIRouter()


@router.post("/rag/ask", response_model=RagOut)
async def rag_ask(data: RagIn):
    return await rag_answer(data.question, data.top_k)