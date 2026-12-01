from tests.conftest import client

def test_health_check(client=client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "AI Hotel Booking Assistant API"
    assert data["docs"] == "/docs"
