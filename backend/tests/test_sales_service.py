from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from fastapi import HTTPException
from app.services.sales_service import SalesService
def test_check_permission_admin():
    user = SimpleNamespace(role="admin")
    SalesService._check_permission(user)
def test_check_permission_customer():
    user = SimpleNamespace(role="customer")
    with pytest.raises(HTTPException) as exc:
        SalesService._check_permission(user)
    assert exc.value.status_code == 403
def test_calculate_total_success():
    result = SalesService._calculate_total(
        Decimal("1000"),
        Decimal("100"),
        Decimal("50")
    )
    assert result == Decimal("950")
def test_calculate_total_discount_exceeds_price():
    with pytest.raises(HTTPException) as exc:
        SalesService._calculate_total(
            Decimal("1000"),
            Decimal("1100"),
            Decimal("50")
        )
    assert exc.value.status_code == 400
def test_create_sale_success(monkeypatch):
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    branch = SimpleNamespace(id=1, is_active=True)
    car = SimpleNamespace(
        id=1,
        branch_id=1,
        sales_enabled=True,
        status="available",
        sale_price=Decimal("1500000")
    )
    queries = []
    for obj in [customer, branch, car]:
        query = MagicMock()
        query.filter.return_value.first.return_value = obj
        queries.append(query)
    db.query.side_effect = queries
    monkeypatch.setattr(
        SalesService,
        "_check_booking_conflict",
        staticmethod(lambda db, car_id: None)
    )
    monkeypatch.setattr(
        SalesService,
        "_check_duplicate_sale",
        staticmethod(lambda db, car_id: None)
    )
    expected_order = SimpleNamespace(id=10)
    monkeypatch.setattr(
        "app.services.sales_service.SalesOrderRepository.create",
        lambda db, data: expected_order
    )
    data = SimpleNamespace(
        customer_id=1,
        branch_id=1,
        car_id=1,
        discount_amount=Decimal("10000"),
        tax_amount=Decimal("5000"),
        order_date=date.today(),
        delivery_date=None,
        notes="Test sale"
    )
    user = SimpleNamespace(role="admin")
    result = SalesService.create(db, data, user)
    assert result == expected_order
def test_create_sale_customer_not_found(monkeypatch):
    db = MagicMock()
    query = MagicMock()
    query.filter.return_value.first.return_value = None
    db.query.return_value = query
    data = SimpleNamespace(customer_id=1)
    user = SimpleNamespace(role="admin")
    with pytest.raises(HTTPException) as exc:
        SalesService.create(db, data, user)
    assert exc.value.status_code == 404
def test_create_sale_inactive_branch(monkeypatch):
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    branch = SimpleNamespace(id=1, is_active=False)
    customer_query = MagicMock()
    customer_query.filter.return_value.first.return_value = customer
    branch_query = MagicMock()
    branch_query.filter.return_value.first.return_value = branch
    db.query.side_effect = [customer_query, branch_query]
    data = SimpleNamespace(customer_id=1, branch_id=1)
    user = SimpleNamespace(role="admin")
    with pytest.raises(HTTPException) as exc:
        SalesService.create(db, data, user)
    assert exc.value.status_code == 400
def test_get_by_id_not_found(monkeypatch):
    db = MagicMock()
    monkeypatch.setattr(
        "app.services.sales_service.SalesOrderRepository.get_by_id",
        lambda db, order_id: None
    )
    user = SimpleNamespace(role="admin")
    with pytest.raises(HTTPException) as exc:
        SalesService.get_by_id(db, 1, user)
    assert exc.value.status_code == 404
def test_get_all_success(monkeypatch):
    db = MagicMock()
    expected = [SimpleNamespace(id=1)]
    monkeypatch.setattr(
        "app.services.sales_service.SalesOrderRepository.get_all",
        lambda db, skip, limit: expected
    )
    user = SimpleNamespace(role="admin")
    result = SalesService.get_all(db, user)
    assert result == expected
def test_update_completed_order_rejected(monkeypatch):
    db = MagicMock()
    order = SimpleNamespace(status="completed")
    monkeypatch.setattr(
        SalesService,
        "get_by_id",
        staticmethod(lambda db, order_id, user: order)
    )
    user = SimpleNamespace(role="admin")
    data = SimpleNamespace(model_dump=lambda **kwargs: {})
    with pytest.raises(HTTPException) as exc:
        SalesService.update(db, 1, data, user)
    assert exc.value.status_code == 409
