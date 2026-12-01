import uuid
from tests.conftest import client

def test_booking_quote_and_creation(client=client):
    # 1. Create a customer
    cust_res = client.post("/customers", json={
        "name": "Booking Tester",
        "email": f"tester_{uuid.uuid4().hex[:6]}@gmail.com",
        "phone": "9876543210"
    })
    assert cust_res.status_code == 200
    cust_id = cust_res.json()["id"]

    # 2. Create a hotel
    hotel_res = client.post("/hotels", json={
        "name": f"Hotel Taj {uuid.uuid4().hex[:4]}",
        "location": "Hyderabad",
        "description": "Premium Palace",
        "price_per_night": 10000.0,
        "total_rooms": 10
    })
    assert hotel_res.status_code == 200
    hotel_id = hotel_res.json()["id"]

    # 3. Request Quote (3 nights x 1 room = 30,000; 20% advance = 6,000)
    quote_res = client.post("/bookings/quote", json={
        "hotel_id": hotel_id,
        "check_in": "2026-12-01",
        "check_out": "2026-12-04",
        "number_of_rooms": 1
    })
    assert quote_res.status_code == 200
    quote = quote_res.json()
    assert quote["nights"] == 3
    assert quote["total_amount"] == 30000.0
    assert quote["advance_percentage"] == 20
    assert quote["advance_amount"] == 6000.0
    assert quote["remaining_amount"] == 24000.0
