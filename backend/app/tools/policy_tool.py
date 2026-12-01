from langchain.tools import tool
from sqlalchemy import select
from app.database import SessionLocal
from app.models.platform_policy import PlatformPolicy
from app.models.policy_chunk import PolicyChunk

@tool
def get_hotel_policy(query: str) -> str:
    """Retrieve platform and hotel cancellation, refund, or check-in policy rules."""
    with SessionLocal() as db:
        # Search platform policies
        policies = db.scalars(select(PlatformPolicy).where(PlatformPolicy.is_active.is_(True))).all()
        policy_texts = [f"[{p.policy_type}] {p.title}: {p.content}" for p in policies]
        
        # Search chunks if any match keyword
        chunks = db.scalars(select(PolicyChunk).limit(5)).all()
        chunk_texts = [c.content for c in chunks if any(word.lower() in c.content.lower() for word in query.split())]
        
        combined = "\n\n".join(policy_texts + chunk_texts)
        if not combined:
            return "Standard Platform Policy: 20% advance payment required upon booking. Full refund for cancellations made 48 hours prior to check-in."
        return combined

