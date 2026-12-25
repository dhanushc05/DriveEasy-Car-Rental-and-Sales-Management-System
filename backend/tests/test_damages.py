from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_damages_health():
    response = client.get("/damages/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_damages_without_token():
    response = client.get("/damages/")

    assert response.status_code == 401


def test_get_damages_by_inspection_without_token():
    response = client.get("/damages/inspection/1")

    assert response.status_code == 401


def test_get_damage_by_id_without_token():
    response = client.get("/damages/1")

    assert response.status_code == 401