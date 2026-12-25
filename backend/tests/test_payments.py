from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_payments_health():
    response = client.get("/payments/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_create_payment_order_without_token():
    response = client.post("/payments/order", json={})

    assert response.status_code == 401


def test_verify_payment_without_token():
    response = client.post("/payments/verify", json={})

    assert response.status_code == 401