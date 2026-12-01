import sys
from pathlib import Path

# Ensure backend directory is in sys.path so 'app' package resolves from any working directory
_backend_dir = Path(__file__).resolve().parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import Base, engine, SessionLocal
from app.db import get_db
import app.models  # Ensures all models are registered on Base.metadata
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate
from app.routers import (
    auth_router,
    hotels_router,
    rooms_router,
    bookings_router,
    payments_router,
    documents_router,
    assistant_router,
    admin_router,
)

app = FastAPI(
    title="AI Hotel Booking and Management System",
    description="Full-stack AI-Powered Hotel Booking API with LangGraph, Razorpay, and RBAC",
    version="2.0.0",
)

# Enable CORS for Streamlit and web frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include domain routers
app.include_router(auth_router)
app.include_router(hotels_router)
app.include_router(rooms_router)
app.include_router(bookings_router)
app.include_router(payments_router)
app.include_router(documents_router)
app.include_router(assistant_router)
app.include_router(admin_router)

@app.get("/")
def root():
    return {"message": "AI Hotel Booking Assistant API", "docs": "/docs"}

# Legacy endpoint for existing TESTS.txt /customers curl command
@app.post("/customers", tags=["Legacy / Compatibility"])
def add_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.email == payload.email).first()
    if existing:
        raise HTTPException(409, "Customer email already exists.")
    customer = Customer(name=payload.name, email=payload.email, phone=payload.phone)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return {"id": customer.id, "name": customer.name, "email": customer.email}
