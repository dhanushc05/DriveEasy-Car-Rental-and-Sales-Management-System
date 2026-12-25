
from unittest.mock import MagicMock, call
from types import SimpleNamespace

import pytest

from app.services.car_service import CarService


def make_query(first=None, all_items=None):
    query = MagicMock()
    query.filter.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.order_by.return_value = query
    query.first.return_value = first
    query.all.return_value = all_items or []
    query.update.return_value = 1
    return query


def test_get_car_by_id():
    db = MagicMock()
    car = SimpleNamespace(id=1)
    db.query.return_value = make_query(first=car)

    assert CarService.get_by_id(db, 1) == car


def test_get_all_cars():
    db = MagicMock()
    cars = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
    db.query.return_value = make_query(all_items=cars)

    assert CarService.get_all(db, 0, 10) == cars


def test_get_customer_cars():
    db = MagicMock()
    cars = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=cars)

    assert CarService.get_customer_cars(db) == cars


def test_search_cars_without_filters():
    db = MagicMock()
    cars = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=cars)

    assert CarService.search(db) == cars


def test_search_cars_with_filters():
    db = MagicMock()
    query = make_query(all_items=[])
    db.query.return_value = query

    result = CarService.search(
        db,
        brand="Hyundai",
        fuel_type="Petrol",
        transmission="Manual",
        min_price=1000,
        max_price=5000,
        branch_id=1,
        purpose="rental"
    )

    assert result == []
    assert query.filter.call_count >= 7


def test_create_car_branch_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    data = SimpleNamespace(branch_id=1)

    with pytest.raises(ValueError, match="Active branch not found"):
        CarService.create(db, data)


def test_create_car_duplicate_registration():
    db = MagicMock()
    query = make_query()
    query.first.side_effect = [
        SimpleNamespace(id=1),
        SimpleNamespace(id=2)
    ]
    db.query.return_value = query

    data = SimpleNamespace(
        branch_id=1,
        registration_number=" tn01ab1234 "
    )

    with pytest.raises(ValueError, match="Registration number already exists"):
        CarService.create(db, data)


def test_update_car_registration_duplicate():
    db = MagicMock()
    query = make_query(first=SimpleNamespace(id=2))
    db.query.return_value = query

    car = SimpleNamespace(id=1)
    data = SimpleNamespace(
        model_dump=lambda exclude_unset: {
            "registration_number": "TN01AB1234"
        }
    )

    with pytest.raises(ValueError, match="Registration number already exists"):
        CarService.update(db, car, data)


def test_update_car_success():
    db = MagicMock()
    db.query.return_value = make_query()

    car = SimpleNamespace(id=1, brand="Hyundai")
    data = SimpleNamespace(
        model_dump=lambda exclude_unset: {"brand": "Toyota"}
    )

    result = CarService.update(db, car, data)

    assert result.brand == "Toyota"
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(car)


def test_delete_car():
    db = MagicMock()
    car = SimpleNamespace(id=1)

    CarService.delete(db, car)

    db.delete.assert_called_once_with(car)
    db.commit.assert_called_once()


def test_get_car_images():
    db = MagicMock()
    images = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=images)

    assert CarService.get_images(db, 1) == images


def test_add_car_image():
    db = MagicMock()
    image = SimpleNamespace(id=1)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            "app.services.car_service.CarImage",
            lambda **kwargs: image
        )

        result = CarService.add_image(
            db, 1, "uploads/car.jpg", False, 0
        )

    assert result == image
    db.add.assert_called_once_with(image)
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(image)