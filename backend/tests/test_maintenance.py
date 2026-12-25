from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_maintenance_health():
    response = client.get("/maintenance/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_maintenance_without_token():
    response = client.get("/maintenance/")

    assert response.status_code == 401


def test_get_maintenance_by_id_without_token():
    response = client.get("/maintenance/1")

    assert response.status_code == 401