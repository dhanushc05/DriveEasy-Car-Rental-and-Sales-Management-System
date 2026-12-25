from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.services.invoice_service import InvoiceService


def make_query(first=None):
    query = MagicMock()
    query.filter.return_value = query
    query.first.return_value = first
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.all.return_value = []
    return query


def make_invoice_data(**overrides):
    values = {
        "invoice_number": "INV-TEST-001",
        "customer_id": 1,
        "booking_id": 10,
        "sales_order_id": None,
        "payment_id": None,
        "subtotal": Decimal("1000"),
        "discount_amount": Decimal("100"),
        "tax_amount": Decimal("50"),
        "due_date": None,
        "status": "unpaid",
        "notes": "Test invoice",
    }
    values.update(overrides)

    return SimpleNamespace(
        model_dump=lambda **kwargs: values.copy()
    )


def test_create_invoice_success():
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(id=10, customer_id=1)

    db.query.side_effect = [
        make_query(first=None),
        make_query(first=customer),
        make_query(first=booking),
    ]

    result = InvoiceService.create_invoice(
        db, make_invoice_data()
    )

    assert result.total_amount == Decimal("950")
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_create_invoice_rejects_duplicate_number():
    db = MagicMock()
    db.query.return_value = make_query(
        first=SimpleNamespace(id=1)
    )

    with pytest.raises(HTTPException) as exc:
        InvoiceService.create_invoice(
            db, make_invoice_data()
        )

    assert exc.value.status_code == 409


def test_create_invoice_rejects_missing_customer():
    db = MagicMock()

    db.query.side_effect = [
        make_query(first=None),
        make_query(first=None),
    ]

    with pytest.raises(HTTPException) as exc:
        InvoiceService.create_invoice(
            db, make_invoice_data()
        )

    assert exc.value.status_code == 404


def test_create_invoice_requires_booking_or_sales_order():
    db = MagicMock()
    customer = SimpleNamespace(id=1)

    db.query.side_effect = [
        make_query(first=None),
        make_query(first=customer),
    ]

    data = make_invoice_data(
        booking_id=None,
        sales_order_id=None
    )

    with pytest.raises(HTTPException) as exc:
        InvoiceService.create_invoice(db, data)

    assert exc.value.status_code == 400


def test_create_invoice_rejects_discount_above_subtotal():
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(id=10, customer_id=1)

    db.query.side_effect = [
        make_query(first=None),
        make_query(first=customer),
        make_query(first=booking),
    ]

    data = make_invoice_data(
        discount_amount=Decimal("1200")
    )

    with pytest.raises(HTTPException) as exc:
        InvoiceService.create_invoice(db, data)

    assert exc.value.status_code == 400


def test_get_invoice_by_id_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(HTTPException) as exc:
        InvoiceService.get_invoice_by_id(db, 999)

    assert exc.value.status_code == 404


def test_get_invoice_by_number_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(HTTPException) as exc:
        InvoiceService.get_invoice_by_number(db, "INV-MISSING")

    assert exc.value.status_code == 404


def test_update_invoice_recalculates_total():
    db = MagicMock()

    invoice = SimpleNamespace(
        id=1,
        subtotal=Decimal("1000"),
        discount_amount=Decimal("100"),
        tax_amount=Decimal("50"),
        total_amount=Decimal("950"),
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {
            "discount_amount": Decimal("200"),
            "tax_amount": Decimal("100"),
        }
    )

    from unittest.mock import patch

    with patch.object(
        InvoiceService,
        "get_invoice_by_id",
        return_value=invoice
    ):
        result = InvoiceService.update_invoice(db, 1, data)

    assert result.total_amount == Decimal("900")
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(invoice)


def test_update_invoice_rejects_discount_above_subtotal():
    db = MagicMock()

    invoice = SimpleNamespace(
        id=1,
        subtotal=Decimal("1000"),
        discount_amount=Decimal("100"),
        tax_amount=Decimal("50"),
        total_amount=Decimal("950"),
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {
            "discount_amount": Decimal("1200")
        }
    )

    from unittest.mock import patch

    with patch.object(
        InvoiceService,
        "get_invoice_by_id",
        return_value=invoice
    ):
        with pytest.raises(HTTPException) as exc:
            InvoiceService.update_invoice(db, 1, data)

    assert exc.value.status_code == 400