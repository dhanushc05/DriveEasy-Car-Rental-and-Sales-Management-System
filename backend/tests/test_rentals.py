from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_rentals_health():
    response = client.get("/rentals/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_rentals_without_token():
    response = client.get("/rentals/")

    assert response.status_code == 401


def test_get_my_rentals_without_token():
    response = client.get("/rentals/me")

    assert response.status_code == 401


def test_get_rental_by_id_without_token():
    response = client.get("/rentals/1")

    assert response.status_code == 401