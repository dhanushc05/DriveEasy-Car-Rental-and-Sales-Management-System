from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_inspections_health():
    response = client.get("/inspections/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_inspections_without_token():
    response = client.get("/inspections/")

    assert response.status_code == 401


def test_get_my_inspections_without_token():
    response = client.get("/inspections/me")

    assert response.status_code == 401


def test_get_inspection_by_id_without_token():
    response = client.get("/inspections/1")

    assert response.status_code == 401