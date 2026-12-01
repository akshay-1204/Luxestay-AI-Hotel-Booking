from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, func
from app.database import Base

class PlatformPolicy(Base):
    __tablename__ = "platform_policies"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    title = Column(String(200), nullable=False)
    policy_type = Column(String(50), default="CANCELLATION")  # CANCELLATION, REFUND, TERMS
    content = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
