from types import SimpleNamespace

from fastapi.testclient import TestClient
from app.main import app
from app.dependencies.auth import get_current_user

client = TestClient(app)


def test_customer_cannot_access_audit_logs():
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=1,
        role="customer"
    )

    try:
        response = client.get("/audit-logs/")
    finally:
        app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 403


def test_admin_can_access_audit_logs():
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=2,
        role="admin"
    )

    try:
        response = client.get("/audit-logs/")
    finally:
        app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 200