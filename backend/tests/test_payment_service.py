from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.services.payment_service import PaymentService


def make_query(first=None):
    query = MagicMock()
    query.filter.return_value = query
    query.first.return_value = first
    return query


def make_user(**overrides):
    values = {
        "id": 1,
        "role": "customer",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_create_payment_rejects_non_customer():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        PaymentService.create_payment_order(
            db,
            SimpleNamespace(booking_id=1, sales_order_id=None),
            make_user(role="admin"),
        )

    assert exc.value.status_code == 403


def test_create_payment_rejects_missing_customer():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(HTTPException) as exc:
        PaymentService.create_payment_order(
            db,
            SimpleNamespace(booking_id=1, sales_order_id=None),
            make_user(),
        )

    assert exc.value.status_code == 404


def test_create_payment_rejects_missing_booking():
    db = MagicMock()
    customer = SimpleNamespace(id=1)

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=None),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.create_payment_order(
            db,
            SimpleNamespace(booking_id=10, sales_order_id=None),
            make_user(),
        )

    assert exc.value.status_code == 404


def test_create_payment_rejects_booking_of_another_customer():
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(
        id=10,
        customer_id=2,
        status="confirmed",
        total_amount=Decimal("1000"),
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=booking),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.create_payment_order(
            db,
            SimpleNamespace(booking_id=10, sales_order_id=None),
            make_user(),
        )

    assert exc.value.status_code == 403


def test_create_payment_rejects_invalid_booking_status():
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(
        id=10,
        customer_id=1,
        status="cancelled",
        total_amount=Decimal("1000"),
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=booking),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.create_payment_order(
            db,
            SimpleNamespace(booking_id=10, sales_order_id=None),
            make_user(),
        )

    assert exc.value.status_code == 400


def test_create_payment_success(monkeypatch):
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(
        id=10,
        customer_id=1,
        status="confirmed",
        total_amount=Decimal("2500"),
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=booking),
        make_query(first=None),
    ]

    monkeypatch.setattr(
        "app.services.payment_service.create_razorpay_order",
        lambda amount, receipt: {"id": "order_test123"},
    )

    result = PaymentService.create_payment_order(
        db,
        SimpleNamespace(booking_id=10, sales_order_id=None),
        make_user(),
    )

    assert result["razorpay_order_id"] == "order_test123"
    assert result["amount"] == 250000
    assert result["currency"] == "INR"

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


def test_verify_payment_rejects_missing_customer():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(HTTPException) as exc:
        PaymentService.verify_payment(
            db, 1, "order1", "payment1", "signature1", make_user()
        )

    assert exc.value.status_code == 404


def test_verify_payment_rejects_missing_payment():
    db = MagicMock()

    customer = SimpleNamespace(id=1)

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=None),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.verify_payment(
            db, 1, "order1", "payment1", "signature1", make_user()
        )

    assert exc.value.status_code == 404


def test_verify_payment_rejects_wrong_order_id():
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    payment = SimpleNamespace(
        id=1,
        customer_id=1,
        status="pending",
        gateway_order_id="correct_order",
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=payment),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.verify_payment(
            db, 1, "wrong_order", "payment1", "signature1", make_user()
        )

    assert exc.value.status_code == 400


def test_verify_payment_already_successful_is_idempotent():
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    payment = SimpleNamespace(
        id=1,
        customer_id=1,
        status="success",
        gateway_payment_id="payment123",
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=payment),
    ]

    result = PaymentService.verify_payment(
        db, 1, "order1", "payment123", "signature1", make_user()
    )

    assert result == payment
    db.commit.assert_not_called()


def test_verify_payment_rejects_different_payment_after_success():
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    payment = SimpleNamespace(
        id=1,
        customer_id=1,
        status="success",
        gateway_payment_id="payment123",
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=payment),
    ]

    with pytest.raises(HTTPException) as exc:
        PaymentService.verify_payment(
            db, 1, "order1", "different_payment",
            "signature1", make_user()
        )

    assert exc.value.status_code == 409


def test_verify_payment_success(monkeypatch):
    db = MagicMock()

    customer = SimpleNamespace(id=1)

    payment = SimpleNamespace(
        id=1,
        customer_id=1,
        status="pending",
        gateway_order_id="order123",
        amount=Decimal("2500"),
        gateway_payment_id=None,
        transaction_id=None,
        paid_at=None,
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=payment),
        make_query(first=None),
    ]

    monkeypatch.setattr(
        "app.services.payment_service.verify_razorpay_signature",
        lambda **kwargs: True,
    )

    monkeypatch.setattr(
        "app.services.payment_service.fetch_razorpay_payment",
        lambda payment_id: {
            "order_id": "order123",
            "amount": 250000,
            "currency": "INR",
            "status": "captured",
        },
    )

    result = PaymentService.verify_payment(
        db,
        1,
        "order123",
        "payment123",
        "signature123",
        make_user(),
    )

    assert result.status == "success"
    assert result.gateway_payment_id == "payment123"
    assert result.transaction_id == "payment123"
    assert result.paid_at is not None

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(payment)


def test_verify_payment_rejects_invalid_signature(monkeypatch):
    db = MagicMock()

    customer = SimpleNamespace(id=1)
    payment = SimpleNamespace(
        id=1,
        customer_id=1,
        status="pending",
        gateway_order_id="order123",
    )

    db.query.side_effect = [
        make_query(first=customer),
        make_query(first=payment),
    ]

    monkeypatch.setattr(
        "app.services.payment_service.verify_razorpay_signature",
        lambda **kwargs: False,
    )

    with pytest.raises(HTTPException) as exc:
        PaymentService.verify_payment(
            db, 1, "order123", "payment123",
            "signature123", make_user()
        )

    assert exc.value.status_code == 400