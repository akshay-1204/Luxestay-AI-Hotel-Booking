from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.user import User
from app.models.customer import Customer
from app.models.owner import HotelOwner
from app.schemas.auth import (
    CustomerRegister, HotelOwnerRegister, LoginRequest, Token, UserResponse
)
from app.security.passwords import get_password_hash, verify_password
from app.security.jwt import create_access_token
from app.security.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register/customer", response_model=Token)
def register_customer(payload: CustomerRegister, db: Session = Depends(get_db)):
    existing = db.scalars(select(User).where(User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    hashed_pw = get_password_hash(payload.password)
    user = User(email=payload.email, hashed_password=hashed_pw, role="CUSTOMER")
    db.add(user)
    db.flush()

    customer = Customer(
        user_id=user.id,
        name=payload.name,
        email=payload.email,
        phone=payload.phone
    )
    db.add(customer)
    db.commit()

    token = create_access_token({"sub": str(user.id), "user_id": user.id, "email": user.email, "role": user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "user_id": user.id,
        "email": user.email
    }

@router.post("/register/hotel-owner", response_model=Token)
def register_hotel_owner(payload: HotelOwnerRegister, db: Session = Depends(get_db)):
    existing = db.scalars(select(User).where(User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    hashed_pw = get_password_hash(payload.password)
    user = User(email=payload.email, hashed_password=hashed_pw, role="HOTEL_OWNER")
    db.add(user)
    db.flush()

    owner = HotelOwner(
        user_id=user.id,
        business_name=payload.business_name,
        phone=payload.phone,
        approval_status="PENDING"
    )
    db.add(owner)
    db.commit()

    token = create_access_token({"sub": str(user.id), "user_id": user.id, "email": user.email, "role": user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "user_id": user.id,
        "email": user.email
    }

@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalars(select(User).where(User.email == payload.email)).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is deactivated.")

    token = create_access_token({"sub": str(user.id), "user_id": user.id, "email": user.email, "role": user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "user_id": user.id,
        "email": user.email
    }

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

