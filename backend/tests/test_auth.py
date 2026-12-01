import uuid
from tests.conftest import client

def test_register_and_login_customer(client=client):
    unique_email = f"cust_{uuid.uuid4().hex[:8]}@example.com"
    reg_payload = {
        "name": "Test Customer",
        "email": unique_email,
        "phone": "9998887776",
        "password": "Password123"
    }
    # Register
    res = client.post("/auth/register/customer", json=reg_payload)
    assert res.status_code == 200
    token_data = res.json()
    assert "access_token" in token_data
    assert token_data["role"] == "CUSTOMER"

    # Login
    login_payload = {
        "email": unique_email,
        "password": "Password123"
    }
    login_res = client.post("/auth/login", json=login_payload)
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

    # /auth/me
    token = login_res.json()["access_token"]
    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == unique_email
