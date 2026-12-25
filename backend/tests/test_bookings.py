from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_bookings_health():
    response = client.get("/bookings/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_bookings_without_token():
    response = client.get("/bookings/")

    assert response.status_code == 401


def test_get_my_bookings_without_token():
    response = client.get("/bookings/me")

    assert response.status_code == 401


def test_booking_availability_without_token():
    response = client.get("/bookings/availability")

    assert response.status_code == 401