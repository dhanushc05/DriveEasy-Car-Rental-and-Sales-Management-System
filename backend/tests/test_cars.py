from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_cars_health_requires_authentication():
    response = client.get("/cars/health")

    assert response.status_code == 401


def test_get_cars_without_token():
    response = client.get("/cars/")

    assert response.status_code == 401


def test_search_cars_without_token():
    response = client.get("/cars/search")

    assert response.status_code == 401