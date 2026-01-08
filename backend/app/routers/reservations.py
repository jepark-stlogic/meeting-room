from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from ..database import get_db
from ..models.reservation import Reservation
from ..models.room import Room
from ..models.user import User
from ..schemas.reservation import ReservationCreate, ReservationResponse
from ..services.auth import get_current_user

router = APIRouter(prefix="/api/reservations", tags=["reservations"])


@router.get("", response_model=List[ReservationResponse])
def get_reservations(
    room_id: Optional[int] = Query(None),
    date_filter: Optional[date] = Query(None, alias="date"),
    db: Session = Depends(get_db)
):
    query = db.query(Reservation)
    
    if room_id:
        query = query.filter(Reservation.room_id == room_id)
    if date_filter:
        query = query.filter(Reservation.date == date_filter)
    
    reservations = query.order_by(Reservation.date, Reservation.start_time).all()
    
    # Add room_name and username to response
    result = []
    for r in reservations:
        res_dict = {
            "id": r.id,
            "room_id": r.room_id,
            "user_id": r.user_id,
            "date": r.date,
            "start_time": r.start_time,
            "end_time": r.end_time,
            "created_at": r.created_at,
            "room_name": r.room.name if r.room else None,
            "username": r.user.username if r.user else None
        }
        result.append(res_dict)
    
    return result


@router.get("/my", response_model=List[ReservationResponse])
def get_my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reservations = db.query(Reservation).filter(
        Reservation.user_id == current_user.id
    ).order_by(Reservation.date.desc(), Reservation.start_time).all()
    
    result = []
    for r in reservations:
        res_dict = {
            "id": r.id,
            "room_id": r.room_id,
            "user_id": r.user_id,
            "date": r.date,
            "start_time": r.start_time,
            "end_time": r.end_time,
            "created_at": r.created_at,
            "room_name": r.room.name if r.room else None,
            "username": r.user.username if r.user else None
        }
        result.append(res_dict)
    
    return result


@router.post("", response_model=ReservationResponse)
def create_reservation(
    reservation: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if room exists
    room = db.query(Room).filter(Room.id == reservation.room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # Check for overlapping reservations
    overlapping = db.query(Reservation).filter(
        and_(
            Reservation.room_id == reservation.room_id,
            Reservation.date == reservation.date,
            Reservation.start_time < reservation.end_time,
            Reservation.end_time > reservation.start_time
        )
    ).first()
    
    if overlapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This time slot is already reserved"
        )
    
    # Create reservation
    db_reservation = Reservation(
        room_id=reservation.room_id,
        user_id=current_user.id,
        date=reservation.date,
        start_time=reservation.start_time,
        end_time=reservation.end_time
    )
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    
    return {
        "id": db_reservation.id,
        "room_id": db_reservation.room_id,
        "user_id": db_reservation.user_id,
        "date": db_reservation.date,
        "start_time": db_reservation.start_time,
        "end_time": db_reservation.end_time,
        "created_at": db_reservation.created_at,
        "room_name": room.name,
        "username": current_user.username
    }


@router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reservation not found"
        )
    
    # Only allow the owner to delete their reservation
    if reservation.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own reservations"
        )
    
    db.delete(reservation)
    db.commit()
    return {"message": "Reservation deleted successfully"}

