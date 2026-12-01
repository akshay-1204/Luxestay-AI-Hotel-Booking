from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import relationship
from app.database import Base

class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    owner_id = Column(Integer, ForeignKey("hotel_owners.id"), nullable=True)
    name = Column(String(150), nullable=False)
    location = Column(String(150), index=True, nullable=False)
    address = Column(String(255), default="")
    description = Column(Text, nullable=True, default="")
    contact_number = Column(String(20), default="")
    email = Column(String(150), default="")
    price_per_night = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_rooms = Column(Integer, default=10, nullable=False)
    is_approved = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    owner = relationship("HotelOwner", back_populates="hotels")
    rooms = relationship("Room", back_populates="hotel", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="hotel")
    documents = relationship("Document", back_populates="hotel")
