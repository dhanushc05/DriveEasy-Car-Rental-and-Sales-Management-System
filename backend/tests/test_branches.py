from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_branches_health_requires_authentication():
    response = client.get("/branches/health")

    assert response.status_code == 401


def test_get_branches_without_token():
    response = client.get("/branches/")

    assert response.status_code == 401


def test_get_my_branch_without_token():
    response = client.get("/branches/me")

    assert response.status_code == 401


def test_get_branch_by_id_without_token():
    response = client.get("/branches/1")

    assert response.status_code == 401