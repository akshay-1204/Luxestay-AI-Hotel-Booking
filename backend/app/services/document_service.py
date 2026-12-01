import os
from typing import Optional, List
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.document import Document
from app.models.policy_chunk import PolicyChunk

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class DocumentService:
    @staticmethod
    def save_document(
        db: Session,
        title: str,
        content: str,
        hotel_id: Optional[int] = None,
        file_type: str = "text"
    ) -> Document:
        file_path = UPLOAD_DIR / f"{title.replace(' ', '_').lower()}_{int(os.times().elapsed)}.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        doc = Document(
            hotel_id=hotel_id,
            title=title,
            file_path=str(file_path),
            file_type=file_type
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # Simple line/paragraph chunking
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        for idx, para in enumerate(paragraphs):
            chunk = PolicyChunk(
                document_id=doc.id,
                chunk_index=idx,
                content=para
            )
            db.add(chunk)
        db.commit()

        return doc

    @staticmethod
    def list_documents(db: Session, hotel_id: Optional[int] = None) -> List[Document]:
        query = select(Document)
        if hotel_id:
            query = query.where(Document.hotel_id == hotel_id)
        return db.scalars(query.order_by(Document.created_at.desc())).all()

document_service = DocumentService()

