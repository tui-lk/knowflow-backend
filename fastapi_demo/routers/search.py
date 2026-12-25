from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool

from core.deps import get_current_user_id
from models.search import SearchIn, SearchOut
from services.search_service import search

router = APIRouter()


@router.post("/search", response_model=SearchOut)
async def search_endpoint(data: SearchIn, user_id: int = Depends(get_current_user_id)):
    hits = await run_in_threadpool(search, data.question, data.top_k, owner_id=user_id)
    return {"question": data.question, "hits": hits}
