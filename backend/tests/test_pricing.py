from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_pricing_health():
    response = client.get("/pricing/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_pricing_rules_without_token():
    response = client.get("/pricing/")

    assert response.status_code == 401


def test_calculate_dynamic_pricing_without_token():
    response = client.get("/pricing/calculate/dynamic")

    assert response.status_code == 401


def test_get_pricing_rule_by_id_without_token():
    response = client.get("/pricing/1")

    assert response.status_code == 401