from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_recommendations_health():
    response = client.get("/recommendations/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_generate_recommendations_without_token():
    response = client.post("/recommendations/generate", json={})

    assert response.status_code == 401


def test_get_my_recommendations_without_token():
    response = client.get("/recommendations/my-recommendations")

    assert response.status_code == 401