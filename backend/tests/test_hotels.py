import uuid
from tests.conftest import client

def test_create_and_list_hotels(client=client):
    hotel_name = f"Grand Hotel {uuid.uuid4().hex[:6]}"
    payload = {
        "name": hotel_name,
        "location": "Hyderabad",
        "description": "5-star luxury stay",
        "price_per_night": 4500.0,
        "total_rooms": 15
    }
    create_res = client.post("/hotels", json=payload)
    assert create_res.status_code == 200
    created = create_res.json()
    assert created["name"] == hotel_name
    assert created["location"] == "Hyderabad"

    # List hotels
    list_res = client.get("/hotels?location=Hyderabad")
    assert list_res.status_code == 200
    hotels = list_res.json()
    assert any(h["id"] == created["id"] for h in hotels)
