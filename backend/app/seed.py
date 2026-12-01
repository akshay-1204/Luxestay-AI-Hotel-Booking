import sys
from pathlib import Path

# Ensure backend directory is in sys.path
_backend_dir = Path(__file__).resolve().parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from sqlalchemy import text
from app.database import Base, engine, SessionLocal
import app.models  # Ensures all models are registered on Base
from app.models.user import User
from app.models.customer import Customer
from app.models.owner import HotelOwner
from app.models.hotel import Hotel
from app.models.room import Room
from app.models.platform_policy import PlatformPolicy
from app.security.passwords import get_password_hash

def seed():
    # 1. Reset and drop legacy tables to apply new schema columns (owner_id, rooms, payments, etc.)
    with engine.begin() as conn:
        conn.execute(text(
            "DROP TABLE IF EXISTS audit_logs, policy_chunks, documents, platform_policies, "
            "payments, bookings, rooms, hotels, hotel_owners, customers, users CASCADE;"
        ))
    
    # 2. Re-create all tables fresh with full schema
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        # 3. Admin Account
        admin = User(
            email="admin@hotelbooking.com",
            hashed_password=get_password_hash("admin123"),
            role="ADMIN",
            is_active=True
        )
        db.add(admin)

        # 4. Hotel Owner Account
        owner_user = User(
            email="owner@hotelbooking.com",
            hashed_password=get_password_hash("owner123"),
            role="HOTEL_OWNER",
            is_active=True
        )
        db.add(owner_user)
        db.flush()

        owner_profile = HotelOwner(
            user_id=owner_user.id,
            business_name="Taj Hospitality Group",
            phone="9876543210",
            approval_status="APPROVED"
        )
        db.add(owner_profile)

        # 5. Customer Account
        cust_user = User(
            email="customer@hotelbooking.com",
            hashed_password=get_password_hash("customer123"),
            role="CUSTOMER",
            is_active=True
        )
        db.add(cust_user)
        db.flush()

        customer_profile = Customer(
            user_id=cust_user.id,
            name="Aarav Sharma",
            email="customer@hotelbooking.com",
            phone="9000000001"
        )
        db.add(customer_profile)

        # 6. Sample Hotels & Rooms
        h1 = Hotel(
            owner_id=owner_profile.id,
            name="Grand Hyderabad Palace",
            location="Hyderabad",
            address="Banjara Hills, Road No 1, Hyderabad",
            description="5-star luxury heritage hotel with panoramic city views and world-class dining.",
            price_per_night=5000.0,
            total_rooms=25,
            is_approved=True,
            is_active=True
        )
        h2 = Hotel(
            owner_id=owner_profile.id,
            name="Lake View Residency",
            location="Hyderabad",
            address="Hussain Sagar Ring Road, Hyderabad",
            description="Serene boutique hotel overlooking the lake with rooftop dining.",
            price_per_night=2500.0,
            total_rooms=15,
            is_approved=True,
            is_active=True
        )
        h3 = Hotel(
            owner_id=owner_profile.id,
            name="Tech Park Executive Suites",
            location="Bengaluru",
            address="Electronic City Phase 1, Bengaluru",
            description="Modern suites designed for tech professionals and business travelers.",
            price_per_night=3800.0,
            total_rooms=20,
            is_approved=True,
            is_active=True
        )
        db.add_all([h1, h2, h3])
        db.flush()

        # Add room categories to Hotel 1
        r1 = Room(
            hotel_id=h1.id,
            room_type="Deluxe Room",
            price_per_night=4500.0,
            total_rooms=15,
            available_rooms=15,
            max_occupancy=2,
            description="King bed, city view, high-speed WiFi, breakfast included."
        )
        r2 = Room(
            hotel_id=h1.id,
            room_type="Royal Presidential Suite",
            price_per_night=9000.0,
            total_rooms=5,
            available_rooms=5,
            max_occupancy=4,
            description="Living room, master bedroom, jacuzzi, butler service."
        )
        
        # Add rooms to Hotel 2
        r3 = Room(
            hotel_id=h2.id,
            room_type="Standard Lake View",
            price_per_night=2500.0,
            total_rooms=10,
            available_rooms=10,
            max_occupancy=2,
            description="Cozy room with balcony overlooking the lake."
        )
        
        # Add rooms to Hotel 3
        r4 = Room(
            hotel_id=h3.id,
            room_type="Executive Studio",
            price_per_night=3800.0,
            total_rooms=15,
            available_rooms=15,
            max_occupancy=2,
            description="Ergonomic workstation, kitchenette, gym access."
        )
        db.add_all([r1, r2, r3, r4])

        # 7. Platform Policies (for AI RAG)
        p1 = PlatformPolicy(
            title="Advance Payment & Cancellation Policy",
            policy_type="CANCELLATION",
            content="A 20% advance payment is required at the time of online reservation to confirm booking. The remaining 80% balance is payable at the hotel reception during check-in. Free cancellation is permitted up to 48 hours prior to check-in with a 100% refund of the advance amount."
        )
        p2 = PlatformPolicy(
            title="Check-In and Check-Out Times",
            policy_type="TERMS",
            content="Standard check-in time across all partner hotels is 12:00 PM (Noon), and check-out time is 11:00 AM. Early check-in or late check-out is subject to room availability and may incur nominal hotel charges."
        )
        db.add_all([p1, p2])

        db.commit()

if __name__ == "__main__":
    seed()
    print("Database tables initialized with updated schema and sample data seeded successfully!")
