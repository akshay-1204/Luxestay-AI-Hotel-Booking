from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    hotel_id = Column(Integer, ForeignKey("hotels.id"), nullable=True)
    title = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), default="text")
    created_at = Column(DateTime, server_default=func.now())

    hotel = relationship("Hotel", back_populates="documents")
    chunks = relationship("PolicyChunk", back_populates="document", cascade="all, delete-orphan")
