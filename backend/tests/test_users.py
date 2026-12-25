from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_users_without_token():
    response = client.get("/users/")

    assert response.status_code == 401


def test_get_user_by_id_without_token():
    response = client.get("/users/1")

    assert response.status_code == 401