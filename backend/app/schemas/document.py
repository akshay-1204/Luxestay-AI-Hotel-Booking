from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentResponse(BaseModel):
    id: int
    hotel_id: Optional[int] = None
    title: str
    file_path: str
    file_type: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

