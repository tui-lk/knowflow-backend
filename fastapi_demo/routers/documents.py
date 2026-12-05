from fastapi import APIRouter, HTTPException

from models.document import DocumentIn, DocumentOut
from services.documents_service import DocumentDuplicateError, create_document

router = APIRouter()


@router.post("/documents", response_model=DocumentOut, status_code=201)
def upload_document(data: DocumentIn):
    try:
        return create_document(data.title, data.content, data.source, data.file_type)
    except DocumentDuplicateError as e:
        raise HTTPException(status_code=409, detail=f"文档已存在，id={e.existing_id}")