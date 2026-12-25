from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_reports_health():
    response = client.get("/reports/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_bookings_report():
    response = client.get("/reports/bookings")

    assert response.status_code == 200


def test_revenue_report():
    response = client.get("/reports/revenue")

    assert response.status_code == 200