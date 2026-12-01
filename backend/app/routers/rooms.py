from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.room import Room
from app.models.hotel import Hotel
from app.schemas.room import RoomCreate, RoomUpdate, RoomResponse, AvailabilityResponse
from app.services.hotel_service import available_room_count

router = APIRouter(tags=["Rooms"])

@router.post("/hotels/{hotel_id}/rooms", response_model=RoomResponse)
def add_room_to_hotel(hotel_id: int, payload: RoomCreate, db: Session = Depends(get_db)):
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    avail = payload.available_rooms if payload.available_rooms is not None else payload.total_rooms
    room = Room(
        hotel_id=hotel_id,
        room_type=payload.room_type,
        price_per_night=payload.price_per_night,
        total_rooms=payload.total_rooms,
        available_rooms=avail,
        max_occupancy=payload.max_occupancy,
        description=payload.description
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    return room

@router.get("/hotels/{hotel_id}/rooms", response_model=List[RoomResponse])
def list_hotel_rooms(hotel_id: int, db: Session = Depends(get_db)):
    return db.scalars(
        select(Room).where(Room.hotel_id == hotel_id, Room.is_active.is_(True))
    ).all()

@router.put("/rooms/{room_id}", response_model=RoomResponse)
def update_room(room_id: int, payload: RoomUpdate, db: Session = Depends(get_db)):
    room = db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(room, k, v)
    db.commit()
    db.refresh(room)
    return room

@router.get("/rooms/{room_id}/availability", response_model=AvailabilityResponse)
def check_room_availability(
    room_id: int,
    check_in: date = Query(...),
    check_out: date = Query(...),
    db: Session = Depends(get_db)
):
    room = db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    try:
        count = available_room_count(db, room.hotel_id, check_in, check_out, room_id=room.id)
        return {
            "hotel_id": room.hotel_id,
            "room_id": room.id,
            "check_in": str(check_in),
            "check_out": str(check_out),
            "available_rooms": count
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

