"""Celery 任务：文档切片 + 向量化。"""

from celery_app import celery_app
from dao.documents_dao import update_status
from services.chunk_service import chunk_document
from services.embedding_service import embed_document


@celery_app.task
def process_document(doc_id):
    """后台处理文档：切片 -> 向量化，状态 processing/ready/failed。"""
    update_status(doc_id, "processing")
    try:
        chunk = chunk_document(doc_id)
        embed = embed_document(doc_id)
    except Exception:
        update_status(doc_id, "failed")
        raise

    update_status(doc_id, "ready")
    return {"doc_id": doc_id, "chunks": chunk["count"], "dim": embed["dim"]}


def enqueue_process(doc_id):
    """把文档处理任务放进队列，返回 task_id。"""
    return process_document.delay(doc_id).id
