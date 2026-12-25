from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_staff_health():
    response = client.get("/staff/health")

    assert response.status_code == 401


def test_get_staff_without_token():
    response = client.get("/staff/")

    assert response.status_code == 401


def test_get_my_staff_profile_without_token():
    response = client.get("/staff/me")

    assert response.status_code == 401


def test_get_staff_by_id_without_token():
    response = client.get("/staff/1")

    assert response.status_code == 401