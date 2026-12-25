from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_dashboard_health():
    response = client.get("/dashboard/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_dashboard_summary():
    response = client.get("/dashboard/summary")

    assert response.status_code == 200
    assert "cars" in response.json()
    assert "bookings" in response.json()
    assert "revenue" in response.json()