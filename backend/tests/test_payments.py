import uuid
from tests.conftest import client

def test_advance_payment_order_and_verification(client=client):
    # 1. Setup Customer & Hotel
    cust_res = client.post("/customers", json={
        "name": "Payment User",
        "email": f"pay_{uuid.uuid4().hex[:6]}@gmail.com",
        "phone": "9876543210"
    })
    cust_id = cust_res.json()["id"]

    hotel_res = client.post("/hotels", json={
        "name": f"Hotel Pay {uuid.uuid4().hex[:4]}",
        "location": "Bengaluru",
        "price_per_night": 5000.0,
        "total_rooms": 10
    })
    hotel_id = hotel_res.json()["id"]

    # 2. Create pending booking (2 nights x 1 room = 10,000; advance 20% = 2,000)
    bk_res = client.post("/bookings", json={
        "customer_id": cust_id,
        "hotel_id": hotel_id,
        "check_in": "2026-12-10",
        "check_out": "2026-12-12",
        "number_of_rooms": 1
    })
    assert bk_res.status_code == 200
    booking = bk_res.json()
    booking_id = booking["id"]
    assert booking["total_amount"] == 10000.0
    assert booking["advance_amount"] == 2000.0

    # 3. Create Razorpay Order
    order_res = client.post("/payments/create-order", json={"booking_id": booking_id})
    assert order_res.status_code == 200
    order_data = order_res.json()
    assert "order_id" in order_data
    assert order_data["amount"] == 2000.0

    # 4. Verify Payment
    verify_res = client.post("/payments/verify", json={
        "booking_id": booking_id,
        "razorpay_order_id": order_data["order_id"],
        "razorpay_payment_id": f"pay_{uuid.uuid4().hex[:10]}",
        "razorpay_signature": "simulated_sig_test"
    })
    assert verify_res.status_code == 200
    assert verify_res.json()["booking_status"] == "CONFIRMED"
