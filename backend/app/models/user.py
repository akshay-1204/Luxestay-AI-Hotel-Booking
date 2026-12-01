from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="CUSTOMER", nullable=False)  # CUSTOMER, HOTEL_OWNER, ADMIN
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    customer = relationship("Customer", back_populates="user", uselist=False)
    hotel_owner = relationship("HotelOwner", back_populates="user", uselist=False)
