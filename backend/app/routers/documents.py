from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db import get_db
from app.schemas.document import DocumentResponse
from app.services.document_service import document_service

router = APIRouter(prefix="/documents", tags=["Documents & RAG"])

class DocumentUploadRequest(BaseModel):
    title: str
    content: str
    hotel_id: Optional[int] = None
    file_type: str = "text"

@router.post("/upload", response_model=DocumentResponse)
def upload_document(payload: DocumentUploadRequest, db: Session = Depends(get_db)):
    doc = document_service.save_document(
        db=db,
        title=payload.title,
        content=payload.content,
        hotel_id=payload.hotel_id,
        file_type=payload.file_type
    )
    return doc

@router.get("", response_model=List[DocumentResponse])
def list_documents(
    hotel_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    return document_service.list_documents(db, hotel_id=hotel_id)

