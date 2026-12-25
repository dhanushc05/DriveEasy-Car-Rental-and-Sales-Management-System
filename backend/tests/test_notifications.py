from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_notifications_without_token():
    response = client.get("/notifications/")

    assert response.status_code == 401


def test_get_my_notifications_without_token():
    response = client.get("/notifications/me")

    assert response.status_code == 401


def test_get_notification_by_id_without_token():
    response = client.get("/notifications/1")

    assert response.status_code == 401