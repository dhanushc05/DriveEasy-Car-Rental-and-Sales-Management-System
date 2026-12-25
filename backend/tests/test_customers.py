from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_customers_health_requires_authentication():
    response = client.get("/customers/health")

    assert response.status_code == 401


def test_get_customers_without_token():
    response = client.get("/customers/")

    assert response.status_code == 401


def test_get_my_customer_profile_without_token():
    response = client.get("/customers/me")

    assert response.status_code == 401


def test_get_customer_by_id_without_token():
    response = client.get("/customers/1")

    assert response.status_code == 401