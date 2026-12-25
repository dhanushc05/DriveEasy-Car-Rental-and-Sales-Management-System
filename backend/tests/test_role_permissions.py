from types import SimpleNamespace

from fastapi.testclient import TestClient
from app.main import app
from app.dependencies.auth import get_current_user

client = TestClient(app)


def test_customer_cannot_access_staff_list():
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=1,
        role="customer"
    )

    try:
        response = client.get("/staff/")
    finally:
        app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 403