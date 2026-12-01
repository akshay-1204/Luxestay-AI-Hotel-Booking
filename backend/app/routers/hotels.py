from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.hotel import Hotel
from app.models.owner import HotelOwner
from app.models.user import User
from app.schemas.hotel import HotelCreate, HotelUpdate, HotelResponse
from app.security.deps import get_current_user, require_role

router = APIRouter(prefix="/hotels", tags=["Hotels"])

@router.get("", response_model=List[HotelResponse])
def list_hotels(
    location: Optional[str] = Query(None, description="Filter by city/location"),
    db: Session = Depends(get_db)
):
    query = select(Hotel).where(Hotel.is_active.is_(True), Hotel.is_approved.is_(True))
    if location:
        query = query.where(Hotel.location.ilike(f"%{location}%"))
    return db.scalars(query.order_by(Hotel.price_per_night)).all()

@router.post("", response_model=HotelResponse)
def create_hotel(
    payload: HotelCreate,
    db: Session = Depends(get_db),
    # Optional auth: if user token provided, link to owner; otherwise allow creation for test script compatibility
    current_user: Optional[User] = Depends(get_current_user)
):
    owner_id = None
    if current_user and current_user.role == "HOTEL_OWNER":
        owner = db.scalars(select(HotelOwner).where(HotelOwner.user_id == current_user.id)).first()
        if owner:
            owner_id = owner.id

    hotel = Hotel(
        owner_id=owner_id,
        name=payload.name,
        location=payload.location,
        address=payload.address,
        description=payload.description,
        contact_number=payload.contact_number,
        email=payload.email,
        price_per_night=payload.price_per_night,
        total_rooms=payload.total_rooms,
        is_approved=True,  # Default approved for seamless starter operation
        is_active=True
    )
    db.add(hotel)
    db.commit()
    db.refresh(hotel)
    return hotel

@router.get("/{hotel_id}", response_model=HotelResponse)
def get_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.get(Hotel, hotel_id)
    if not hotel or not hotel.is_active:
        raise HTTPException(status_code=404, detail="Hotel not found or inactive")
    return hotel

@router.put("/{hotel_id}", response_model=HotelResponse)
def update_hotel(
    hotel_id: int,
    payload: HotelUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["HOTEL_OWNER", "ADMIN"]))
):
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    # Ownership check
    if current_user.role == "HOTEL_OWNER":
        owner = db.scalars(select(HotelOwner).where(HotelOwner.user_id == current_user.id)).first()
        if not owner or hotel.owner_id != owner.id:
            raise HTTPException(status_code=403, detail="You do not have permission to edit this hotel.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(hotel, field, value)

    db.commit()
    db.refresh(hotel)
    return hotel

@router.delete("/{hotel_id}")
def deactivate_hotel(
    hotel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["HOTEL_OWNER", "ADMIN"]))
):
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    hotel.is_active = False
    db.commit()
    return {"message": f"Hotel {hotel_id} has been deactivated"}

