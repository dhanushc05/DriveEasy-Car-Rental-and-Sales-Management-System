
from unittest.mock import MagicMock
from types import SimpleNamespace

import pytest

from app.services.car_comparison_service import CarComparisonService


def make_query(first=None, all_items=None):
    query = MagicMock()
    query.filter.return_value = query
    query.options.return_value = query
    query.order_by.return_value = query
    query.first.return_value = first
    query.all.return_value = all_items or []
    return query


def test_create_comparison_customer_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    data = SimpleNamespace(title="My comparison")

    with pytest.raises(ValueError, match="Customer not found"):
        CarComparisonService.create_comparison(db, 1, data)


def test_get_comparison_by_id():
    db = MagicMock()
    comparison = SimpleNamespace(id=1)
    db.query.return_value = make_query(first=comparison)

    assert CarComparisonService.get_by_id(db, 1) == comparison


def test_get_customer_comparisons():
    db = MagicMock()
    comparisons = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=comparisons)

    assert CarComparisonService.get_customer_comparisons(db, 1) == comparisons


def test_add_car_comparison_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(ValueError, match="Comparison not found"):
        CarComparisonService.add_car(db, 1, 1, 2)


def test_add_car_not_found():
    db = MagicMock()
    comparison = SimpleNamespace(id=1)
    query = make_query()
    query.first.side_effect = [comparison, None]
    db.query.return_value = query

    with pytest.raises(ValueError, match="Car not found"):
        CarComparisonService.add_car(db, 1, 1, 2)


def test_add_duplicate_car():
    db = MagicMock()
    comparison = SimpleNamespace(id=1)
    car = SimpleNamespace(id=2)
    existing = SimpleNamespace(id=3)

    query = make_query()
    query.first.side_effect = [comparison, car, existing]
    db.query.return_value = query

    with pytest.raises(ValueError, match="already exists"):
        CarComparisonService.add_car(db, 1, 1, 2)


def test_get_comparison_details_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(ValueError, match="Comparison not found"):
        CarComparisonService.get_comparison_details(db, 1, 1)


def test_get_comparison_details_success():
    db = MagicMock()
    comparison = SimpleNamespace(id=1)
    car = SimpleNamespace(id=2)
    item = SimpleNamespace(car=car)

    query = make_query()
    query.first.return_value = comparison
    query.all.return_value = [item]
    db.query.return_value = query

    result = CarComparisonService.get_comparison_details(db, 1, 1)

    assert result["comparison"] == comparison
    assert result["cars"] == [car]


def test_remove_car_not_found():
    db = MagicMock()
    comparison = SimpleNamespace(id=1)
    query = make_query()
    query.first.side_effect = [comparison, None]
    db.query.return_value = query

    with pytest.raises(ValueError, match="Car not found in this comparison"):
        CarComparisonService.remove_car(db, 1, 1, 2)


def test_delete_comparison_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(ValueError, match="Comparison not found"):
        CarComparisonService.delete_comparison(db, 1, 1)
