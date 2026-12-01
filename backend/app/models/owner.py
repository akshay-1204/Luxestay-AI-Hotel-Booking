from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base

class HotelOwner(Base):
    __tablename__ = "hotel_owners"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    business_name = Column(String(150), nullable=False)
    phone = Column(String(20), default="")
    approval_status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REJECTED
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="hotel_owner")
    hotels = relationship("Hotel", back_populates="owner")
