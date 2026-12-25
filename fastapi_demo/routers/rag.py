from fastapi import APIRouter, Depends

from core.deps import get_current_user_id
from core.limiter import rate_limit
from models.rag import RagIn, RagOut
from services.rag_service import rag_answer

router = APIRouter()

rag_limiter = rate_limit("rag", limit=10, window_seconds=60)


@router.post("/rag/ask", response_model=RagOut)
async def rag_ask(
    data: RagIn,
    user_id: int = Depends(get_current_user_id),
    _: None = Depends(rag_limiter),
):
    return await rag_answer(data.question, data.top_k, owner_id=user_id)
