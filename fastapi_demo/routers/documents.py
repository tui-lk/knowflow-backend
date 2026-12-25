from pathlib import Path

from celery.result import AsyncResult
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from celery_app import celery_app
from core.deps import get_current_user_id
from models.document import (
    ChunkOut,
    DocumentIn,
    DocumentOut,
    EmbedOut,
    TaskOut,
    TaskStatusOut,
)
from services.chunk_service import DocumentNotFoundError, chunk_document
from services.documents_service import (
    DocumentDuplicateError,
    create_document,
    get_document,
)
from services.embedding_service import embed_document
from services.pdf_service import PdfParseError, extract_text
from tasks import enqueue_process, parse_task_token

router = APIRouter()

MAX_PDF_BYTES = 20 * 1024 * 1024


@router.post("/documents", response_model=DocumentOut, status_code=201)
def upload_document(data: DocumentIn, user_id: int = Depends(get_current_user_id)):
    try:
        return create_document(user_id, data.title, data.content, data.source, data.file_type)
    except DocumentDuplicateError as e:
        raise HTTPException(status_code=409, detail=f"文档已存在，id={e.existing_id}")


@router.post("/documents/pdf", response_model=TaskOut, status_code=202)
async def upload_pdf(
    file: UploadFile = File(...),
    title: str | None = Form(default=None, max_length=200),
    source: str | None = Form(default=None, max_length=500),
    user_id: int = Depends(get_current_user_id),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="PDF 文件为空")
    if len(data) > MAX_PDF_BYTES:
        raise HTTPException(status_code=413, detail="PDF 文件过大，最大 20MB")

    try:
        content = await run_in_threadpool(extract_text, data)
    except PdfParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    filename = file.filename or ""
    raw_title = (title or Path(filename).stem or "").strip()
    final_title = (raw_title or "未命名 PDF")[:200]
    final_source = (source or filename or None)
    if final_source is not None:
        final_source = final_source[:500]

    try:
        doc = create_document(user_id, final_title, content, final_source, "pdf")
    except DocumentDuplicateError as exc:
        raise HTTPException(status_code=409, detail=f"文档已存在，id={exc.existing_id}")

    task_id = await run_in_threadpool(enqueue_process, doc["id"], user_id)
    return {"doc_id": doc["id"], "task_id": task_id, "status": "queued"}


@router.post("/documents/{doc_id}/process", response_model=TaskOut, status_code=202)
async def process_document_endpoint(
    doc_id: int, user_id: int = Depends(get_current_user_id)
):
    doc = await run_in_threadpool(get_document, doc_id, user_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="文档不存在")

    task_id = await run_in_threadpool(enqueue_process, doc_id, user_id)
    return {"doc_id": doc_id, "task_id": task_id, "status": "queued"}


def _task_status(task_id):
    result = AsyncResult(task_id, app=celery_app)
    state = result.state
    payload = result.result if state == "SUCCESS" else None
    if not isinstance(payload, dict):
        payload = None
    return {"task_id": task_id, "state": state, "result": payload}


@router.get("/tasks/{task_id}", response_model=TaskStatusOut)
def get_task_status(task_id: str, user_id: int = Depends(get_current_user_id)):
    raw_task_id = parse_task_token(task_id, user_id)
    if raw_task_id is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    payload = _task_status(raw_task_id)
    payload["task_id"] = task_id
    return payload


@router.post("/documents/{doc_id}/chunks", response_model=ChunkOut)
async def chunk_document_endpoint(doc_id: int, user_id: int = Depends(get_current_user_id)):
    doc = await run_in_threadpool(get_document, doc_id, user_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="文档不存在")
    try:
        return await run_in_threadpool(chunk_document, doc_id)
    except DocumentNotFoundError:
        raise HTTPException(status_code=404, detail="文档不存在")


@router.post("/documents/{doc_id}/embeddings", response_model=EmbedOut)
async def embed_document_endpoint(doc_id: int, user_id: int = Depends(get_current_user_id)):
    doc = await run_in_threadpool(get_document, doc_id, user_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="文档不存在")
    try:
        return await run_in_threadpool(embed_document, doc_id)
    except DocumentNotFoundError:
        raise HTTPException(status_code=404, detail="文档不存在")
