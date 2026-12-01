from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import relationship
from app.database import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    hotel_id = Column(Integer, ForeignKey("hotels.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=True)
    check_in = Column(Date, nullable=False)
    check_out = Column(Date, nullable=False)
    number_of_rooms = Column(Integer, nullable=False, default=1)
    guests = Column(Integer, default=1)
    total_nights = Column(Integer, default=1)
    price_per_night = Column(Numeric(10, 2), default=0.0)
    total_amount = Column(Numeric(10, 2), nullable=False)
    advance_amount = Column(Numeric(10, 2), default=0.0)
    remaining_amount = Column(Numeric(10, 2), default=0.0)
    status = Column(String(20), default="CONFIRMED", index=True)  # PENDING_PAYMENT, CONFIRMED, CANCELLED, EXPIRED
    payment_status = Column(String(20), default="PENDING")
    created_at = Column(DateTime, server_default=func.now())

    hotel = relationship("Hotel", back_populates="bookings")
    customer = relationship("Customer", back_populates="bookings")
    room = relationship("Room", back_populates="bookings")
    payments = relationship("Payment", back_populates="booking", cascade="all, delete-orphan")
