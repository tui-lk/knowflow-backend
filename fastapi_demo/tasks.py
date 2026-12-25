"""Celery 任务：文档切片 + 向量化。"""

import hashlib
import hmac
import uuid

from celery_app import celery_app
from core.config import JWT_SECRET
from dao.documents_dao import update_status
from services.chunk_service import chunk_document
from services.embedding_service import embed_document


def make_task_token(task_id, owner_id):
    """把 Celery task id 与所有者绑定，返回给轮询接口的签名不透明 token。"""
    message = f"{task_id}:{owner_id}".encode("utf-8")
    signature = hmac.new(JWT_SECRET.encode("utf-8"), message, hashlib.sha256).hexdigest()
    return f"{task_id}.{owner_id}.{signature}"


def parse_task_token(token, owner_id):
    """只接受属于当前所有者的签名 token；无效或别人的一律返回 None。"""
    if not isinstance(token, str):
        return None
    parts = token.split(".")
    if len(parts) != 3:
        return None
    task_id, owner_raw, signature = parts
    if not task_id or not owner_raw.isdigit() or int(owner_raw) != owner_id:
        return None
    expected = hmac.new(
        JWT_SECRET.encode("utf-8"),
        f"{task_id}:{owner_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return task_id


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


def enqueue_process(doc_id, owner_id):
    """把文档处理任务放进队列，返回绑定所有者的签名 task token。"""
    task_id = uuid.uuid4().hex
    process_document.apply_async(args=[doc_id], task_id=task_id)
    return make_task_token(task_id, owner_id)
