from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "Welcome to DriveEasy" in response.json()["message"]


def test_auth_me_without_token():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_audit_logs_without_token():
    response = client.get("/audit-logs/")

    assert response.status_code == 401

def test_login_with_invalid_credentials():
    response = client.post(
        "/auth/login",
        json={
            "email": "invalid_test_user@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_login_with_missing_fields():
    response = client.post(
        "/auth/login",
        json={}
    )

    assert response.status_code == 422

def test_auth_me_with_invalid_token():
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.test.token"}
    )

    assert response.status_code == 401


def test_cars_with_invalid_token():
    response = client.get(
        "/cars/",
        headers={"Authorization": "Bearer invalid.test.token"}
    )

    assert response.status_code == 401  