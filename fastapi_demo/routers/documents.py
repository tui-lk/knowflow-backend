from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from core.deps import get_current_user
from models.document import ChunkOut, DocumentIn, DocumentOut, EmbedOut
from services.chunk_service import DocumentNotFoundError, chunk_document
from services.documents_service import DocumentDuplicateError, create_document
from services.embedding_service import embed_document

router = APIRouter()


@router.post("/documents", response_model=DocumentOut, status_code=201)
def upload_document(data: DocumentIn, username: str = Depends(get_current_user)):
    try:
        return create_document(data.title, data.content, data.source, data.file_type)
    except DocumentDuplicateError as e:
        raise HTTPException(status_code=409, detail=f"文档已存在，id={e.existing_id}")


@router.post("/documents/{doc_id}/chunks", response_model=ChunkOut)
async def chunk_document_endpoint(doc_id: int, username: str = Depends(get_current_user)):
    try:
        return await run_in_threadpool(chunk_document, doc_id)
    except DocumentNotFoundError:
        raise HTTPException(status_code=404, detail="文档不存在")


@router.post("/documents/{doc_id}/embeddings", response_model=EmbedOut)
async def embed_document_endpoint(doc_id: int, username: str = Depends(get_current_user)):
    try:
        return await run_in_threadpool(embed_document, doc_id)
    except DocumentNotFoundError:
        raise HTTPException(status_code=404, detail="文档不存在")
