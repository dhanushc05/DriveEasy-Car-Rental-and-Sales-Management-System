from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_sales_health():
    response = client.get("/sales/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_sales_without_token():
    response = client.get("/sales/")

    assert response.status_code == 401


def test_get_sales_order_without_token():
    response = client.get("/sales/1")

    assert response.status_code == 401