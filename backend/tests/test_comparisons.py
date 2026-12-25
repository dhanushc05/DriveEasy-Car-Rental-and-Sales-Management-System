from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_comparisons_health():
    response = client.get("/comparisons/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_comparisons_without_token():
    response = client.get("/comparisons/")

    assert response.status_code == 401