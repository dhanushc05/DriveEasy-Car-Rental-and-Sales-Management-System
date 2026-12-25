from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_reviews_health():
    response = client.get("/reviews/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_reviews_without_token():
    response = client.get("/reviews/")

    assert response.status_code == 401


def test_get_my_reviews_without_token():
    response = client.get("/reviews/my-reviews")

    assert response.status_code == 401


def test_get_car_rating():
    response = client.get("/reviews/car/1/rating")

    assert response.status_code in [200, 401]