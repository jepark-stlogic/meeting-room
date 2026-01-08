from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class RoomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    capacity: Optional[int] = None


class RoomResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    capacity: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

