from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_invoices_health():
    response = client.get("/invoices/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_invoices_without_token():
    response = client.get("/invoices/")

    assert response.status_code == 401


def test_get_invoice_by_id_without_token():
    response = client.get("/invoices/1")

    assert response.status_code == 401