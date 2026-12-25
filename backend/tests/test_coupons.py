from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_coupons_health():
    response = client.get("/coupons/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_coupons_without_token():
    response = client.get("/coupons/")

    assert response.status_code == 401


def test_validate_coupon_without_token():
    response = client.post("/coupons/validate", json={})

    assert response.status_code == 401


def test_redeem_coupon_without_token():
    response = client.post("/coupons/redeem", json={})

    assert response.status_code == 401
    