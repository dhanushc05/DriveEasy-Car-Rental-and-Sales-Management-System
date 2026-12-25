
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.pricing_service import PricingService


def make_data(**overrides):
    values = {
        "rule_name": "Weekend Pricing",
        "pricing_type": "percentage",
        "adjustment_value": Decimal("10"),
        "start_date": date.today(),
        "end_date": date.today() + timedelta(days=30),
        "car_id": None,
        "branch_id": None,
        "priority": 1,
        "is_active": True,
    }
    values.update(overrides)

    return SimpleNamespace(
        model_dump=lambda **kwargs: values.copy(),
        **values
    )


def make_query(result=None):
    query = MagicMock()
    query.filter.return_value = query
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.first.return_value = result
    query.all.return_value = result if isinstance(result, list) else []
    return query


# CREATE RULE TESTS

def test_create_rule_success():
    db = MagicMock()

    result = PricingService.create_rule(db, make_data())

    assert result.rule_name == "Weekend Pricing"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_create_rule_invalid_dates():
    db = MagicMock()

    data = make_data(
        start_date=date.today(),
        end_date=date.today() - timedelta(days=1)
    )

    with pytest.raises(ValueError, match="End date must be after start date"):
        PricingService.create_rule(db, data)


def test_create_rule_invalid_pricing_type():
    db = MagicMock()

    with pytest.raises(ValueError, match="Pricing type"):
        PricingService.create_rule(
            db, make_data(pricing_type="invalid")
        )


def test_create_rule_percentage_below_minus_100():
    db = MagicMock()

    with pytest.raises(ValueError, match="less than -100"):
        PricingService.create_rule(
            db,
            make_data(adjustment_value=Decimal("-101"))
        )


def test_create_rule_car_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    with pytest.raises(ValueError, match="Car not found"):
        PricingService.create_rule(
            db, make_data(car_id=99)
        )


def test_create_rule_branch_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    with pytest.raises(ValueError, match="Branch not found"):
        PricingService.create_rule(
            db, make_data(branch_id=99)
        )


def test_create_rule_with_valid_car():
    db = MagicMock()
    db.query.return_value = make_query(SimpleNamespace(id=1))

    result = PricingService.create_rule(
        db, make_data(car_id=1)
    )

    assert result.car_id == 1


def test_create_rule_with_valid_branch():
    db = MagicMock()
    db.query.return_value = make_query(SimpleNamespace(id=1))

    result = PricingService.create_rule(
        db, make_data(branch_id=1)
    )

    assert result.branch_id == 1


def test_create_rule_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        PricingService.create_rule(db, make_data())

    db.rollback.assert_called_once()


# GET RULE TESTS

def test_get_by_id_success():
    db = MagicMock()
    rule = SimpleNamespace(id=1)
    db.query.return_value = make_query(rule)

    result = PricingService.get_by_id(db, 1)

    assert result == rule


def test_get_by_id_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    result = PricingService.get_by_id(db, 99)

    assert result is None


def test_get_all_rules():
    db = MagicMock()
    rules = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
    query = make_query(rules)
    db.query.return_value = query

    result = PricingService.get_all(db, skip=0, limit=10)

    assert result == rules
    query.offset.assert_called_once_with(0)
    query.limit.assert_called_once_with(10)


# UPDATE RULE TESTS

def test_update_rule_success():
    db = MagicMock()
    rule = SimpleNamespace(rule_name="Old Name")

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"rule_name": "New Name"}
    )

    result = PricingService.update_rule(db, rule, data)

    assert result.rule_name == "New Name"
    db.commit.assert_called_once()


def test_update_rule_invalid_dates():
    db = MagicMock()
    rule = SimpleNamespace(
        start_date=date.today(),
        end_date=date.today() + timedelta(days=10)
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {
            "start_date": date.today(),
            "end_date": date.today() - timedelta(days=1)
        }
    )

    with pytest.raises(ValueError, match="End date must be after start date"):
        PricingService.update_rule(db, rule, data)


def test_update_rule_invalid_type():
    db = MagicMock()
    rule = SimpleNamespace()

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {
            "pricing_type": "invalid"
        }
    )

    with pytest.raises(ValueError, match="Pricing type"):
        PricingService.update_rule(db, rule, data)


def test_update_rule_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")
    rule = SimpleNamespace(rule_name="Old Name")

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"rule_name": "New Name"}
    )

    with pytest.raises(Exception, match="Database error"):
        PricingService.update_rule(db, rule, data)

    db.rollback.assert_called_once()


# DELETE RULE TESTS

def test_delete_rule_success():
    db = MagicMock()
    rule = SimpleNamespace(id=1)

    result = PricingService.delete_rule(db, rule)

    assert result is True
    db.delete.assert_called_once_with(rule)
    db.commit.assert_called_once()


def test_delete_rule_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        PricingService.delete_rule(db, SimpleNamespace(id=1))

    db.rollback.assert_called_once()


# RENTAL PRICE TESTS

def test_calculate_rental_price():
    result = PricingService.calculate_rental_price(
        Decimal("2500"), 3
    )

    assert result == Decimal("7500")


def test_calculate_rental_price_invalid_days():
    with pytest.raises(ValueError, match="greater than zero"):
        PricingService.calculate_rental_price(
            Decimal("2500"), 0
        )


# DISCOUNT TESTS

def test_calculate_discount():
    result = PricingService.calculate_discount(
        Decimal("1000"), Decimal("10")
    )

    assert result == Decimal("100")


def test_calculate_discount_invalid_amount():
    with pytest.raises(ValueError, match="Invalid amount"):
        PricingService.calculate_discount(
            Decimal("-100"), Decimal("10")
        )


def test_calculate_discount_invalid_percentage():
    with pytest.raises(ValueError, match="Invalid amount"):
        PricingService.calculate_discount(
            Decimal("1000"), Decimal("101")
        )


# DYNAMIC PRICE TESTS

def test_dynamic_price_without_matching_rule():
    db = MagicMock()
    db.query.return_value = make_query([])

    result = PricingService.calculate_dynamic_price(
        db,
        car_id=1,
        branch_id=1,
        daily_rate=Decimal("2500"),
        booking_date=date.today()
    )

    assert result["original_daily_rate"] == Decimal("2500")
    assert result["adjusted_daily_rate"] == Decimal("2500")
    assert result["applied_rule"] is None


def test_dynamic_price_percentage_rule():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=None,
        branch_id=None,
        pricing_type="percentage",
        adjustment_value=Decimal("10"),
        rule_name="Weekend Pricing"
    )

    db.query.return_value = make_query([rule])

    result = PricingService.calculate_dynamic_price(
        db,
        car_id=1,
        branch_id=1,
        daily_rate=Decimal("2500"),
        booking_date=date.today()
    )

    assert result["adjusted_daily_rate"] == Decimal("2750")
    assert result["applied_rule"] == "Weekend Pricing"


def test_dynamic_price_fixed_rule():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=None,
        branch_id=None,
        pricing_type="fixed",
        adjustment_value=Decimal("500"),
        rule_name="Holiday Pricing"
    )

    db.query.return_value = make_query([rule])

    result = PricingService.calculate_dynamic_price(
        db,
        car_id=1,
        branch_id=1,
        daily_rate=Decimal("2500"),
        booking_date=date.today()
    )

    assert result["adjusted_daily_rate"] == Decimal("3000")


def test_dynamic_price_skips_other_car_rule():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=99,
        branch_id=None,
        pricing_type="percentage",
        adjustment_value=Decimal("10"),
        rule_name="Other Car Rule"
    )

    db.query.return_value = make_query([rule])

    result = PricingService.calculate_dynamic_price(
        db,
        car_id=1,
        branch_id=1,
        daily_rate=Decimal("2500"),
        booking_date=date.today()
    )

    assert result["applied_rule"] is None


def test_dynamic_price_skips_other_branch_rule():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=None,
        branch_id=99,
        pricing_type="percentage",
        adjustment_value=Decimal("10"),
        rule_name="Other Branch Rule"
    )

    db.query.return_value = make_query([rule])

    result = PricingService.calculate_dynamic_price(
        db,
        car_id=1,
        branch_id=1,
        daily_rate=Decimal("2500"),
        booking_date=date.today()
    )

    assert result["applied_rule"] is None


def test_dynamic_price_rejects_negative_final_price():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=None,
        branch_id=None,
        pricing_type="fixed",
        adjustment_value=Decimal("-200"),
        rule_name="Negative Price Rule"
    )

    db.query.return_value = make_query([rule])

    with pytest.raises(ValueError, match="Final price cannot be negative"):
        PricingService.calculate_dynamic_price(
            db,
            car_id=1,
            branch_id=1,
            daily_rate=Decimal("100"),
            booking_date=date.today()
        )


def test_dynamic_price_invalid_rule_type():
    db = MagicMock()

    rule = SimpleNamespace(
        car_id=None,
        branch_id=None,
        pricing_type="invalid",
        adjustment_value=Decimal("10"),
        rule_name="Invalid Rule"
    )

    db.query.return_value = make_query([rule])

    with pytest.raises(ValueError, match="Invalid pricing rule type"):
        PricingService.calculate_dynamic_price(
            db,
            car_id=1,
            branch_id=1,
            daily_rate=Decimal("2500"),
            booking_date=date.today()
        )
