import hashlib

from dao.documents_dao import (
    DocumentExistsError,
    find_by_hash,
    find_by_id,
    find_by_id_for_owner,
    insert_document,
)


class DocumentDuplicateError(Exception):
    """文档已存在，带上已有记录的 id。"""

    def __init__(self, existing_id):
        self.existing_id = existing_id
        super().__init__(f"document exists: {existing_id}")


def get_document(doc_id, owner_id):
    return find_by_id_for_owner(doc_id, owner_id)


def create_document(owner_id, title, content, source=None, file_type=None):
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

    existing = find_by_hash(owner_id, content_hash)
    if existing:
        raise DocumentDuplicateError(existing["id"])

    try:
        new_id = insert_document(owner_id, title, content, content_hash, source, file_type)
    except DocumentExistsError:
        # 并发兜底：两个请求同时查到“不存在”，唯一索引挡住第二个
        existing = find_by_hash(owner_id, content_hash)
        raise DocumentDuplicateError(existing["id"] if existing else None)

    return find_by_id(new_id)
