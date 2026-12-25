from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.coupon_service import CouponService


def make_query(first=None, all_data=None, count=0):
    query = MagicMock()
    query.filter.return_value = query
    query.order_by.return_value = query
    query.with_for_update.return_value = query
    query.first.return_value = first
    query.all.return_value = all_data or []
    query.count.return_value = count
    return query


def make_coupon(**overrides):
    values = {
        "id": 1,
        "code": "SAVE10",
        "description": "Test coupon",
        "discount_type": "percentage",
        "discount_value": Decimal("10"),
        "minimum_order_amount": Decimal("100"),
        "maximum_discount_amount": Decimal("500"),
        "start_date": date.today(),
        "expiry_date": date.today() + timedelta(days=30),
        "usage_limit": 100,
        "usage_limit_per_customer": 2,
        "used_count": 0,
        "is_active": True,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_calculate_percentage_discount():
    coupon = make_coupon()

    result = CouponService.calculate_discount(
        coupon, Decimal("1000")
    )

    assert result == Decimal("100.00")


def test_calculate_fixed_discount():
    coupon = make_coupon(
        discount_type="fixed",
        discount_value=Decimal("200")
    )

    result = CouponService.calculate_discount(
        coupon, Decimal("1000")
    )

    assert result == Decimal("200.00")


def test_calculate_discount_respects_maximum():
    coupon = make_coupon(
        discount_value=Decimal("50"),
        maximum_discount_amount=Decimal("100")
    )

    result = CouponService.calculate_discount(
        coupon, Decimal("1000")
    )

    assert result == Decimal("100.00")


def test_calculate_discount_cannot_exceed_order_amount():
    coupon = make_coupon(
        discount_type="fixed",
        discount_value=Decimal("500")
    )

    result = CouponService.calculate_discount(
        coupon, Decimal("200")
    )

    assert result == Decimal("200.00")


def test_calculate_discount_rejects_zero_amount():
    coupon = make_coupon()

    with pytest.raises(ValueError, match="greater than zero"):
        CouponService.calculate_discount(coupon, Decimal("0"))


def test_calculate_discount_rejects_below_minimum():
    coupon = make_coupon()

    with pytest.raises(ValueError, match="Minimum order"):
        CouponService.calculate_discount(coupon, Decimal("50"))


def test_calculate_discount_rejects_invalid_type():
    coupon = make_coupon(discount_type="invalid")

    with pytest.raises(ValueError, match="Invalid discount type"):
        CouponService.calculate_discount(coupon, Decimal("500"))


def test_create_coupon_success():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    data = SimpleNamespace(
        code=" save10 ",
        description="Test coupon",
        discount_type="percentage",
        discount_value=Decimal("10"),
        minimum_order_amount=Decimal("100"),
        maximum_discount_amount=Decimal("500"),
        start_date=date.today(),
        expiry_date=date.today() + timedelta(days=30),
        usage_limit=100,
        usage_limit_per_customer=2,
        is_active=True,
    )

    result = CouponService.create_coupon(db, data)

    assert result.code == "SAVE10"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_create_coupon_rejects_duplicate():
    db = MagicMock()
    db.query.return_value = make_query(first=make_coupon())

    data = SimpleNamespace(code="SAVE10")

    with pytest.raises(ValueError, match="already exists"):
        CouponService.create_coupon(db, data)


def test_create_coupon_rejects_invalid_dates():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    data = SimpleNamespace(
        code="NEW10",
        start_date=date.today(),
        expiry_date=date.today() - timedelta(days=1),
    )

    with pytest.raises(ValueError, match="Expiry date"):
        CouponService.create_coupon(db, data)


def test_get_coupon_by_id():
    db = MagicMock()
    coupon = make_coupon()
    db.query.return_value = make_query(first=coupon)

    result = CouponService.get_coupon_by_id(db, 1)

    assert result == coupon


def test_delete_coupon_success():
    db = MagicMock()
    coupon = make_coupon()

    db.query.side_effect = [
        make_query(first=coupon),
        make_query(first=None),
    ]

    result = CouponService.delete_coupon(db, 1)

    assert result is True
    db.delete.assert_called_once_with(coupon)
    db.commit.assert_called_once()