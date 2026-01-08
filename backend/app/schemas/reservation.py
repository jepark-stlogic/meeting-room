from pydantic import BaseModel
from datetime import date, time, datetime
from typing import Optional


class ReservationCreate(BaseModel):
    room_id: int
    date: date
    start_time: time
    end_time: time


class ReservationResponse(BaseModel):
    id: int
    room_id: int
    user_id: int
    date: date
    start_time: time
    end_time: time
    created_at: datetime
    room_name: Optional[str] = None
    username: Optional[str] = None

    class Config:
        from_attributes = True

