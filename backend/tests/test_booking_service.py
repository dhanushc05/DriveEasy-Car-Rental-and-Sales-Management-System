from datetime import date, timedelta
from unittest.mock import MagicMock
from types import SimpleNamespace

import pytest

from app.services.booking_service import BookingService


def make_query(first=None, all_items=None):
    query = MagicMock()
    query.filter.return_value = query
    query.with_for_update.return_value = query
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.first.return_value = first
    query.all.return_value = all_items or []
    return query


def test_check_availability_success():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    result = BookingService.check_availability(
        db, 1, date.today(), date.today() + timedelta(days=3)
    )

    assert result is True


def test_check_availability_unavailable():
    db = MagicMock()
    db.query.return_value = make_query(first=SimpleNamespace(id=1))

    result = BookingService.check_availability(
        db, 1, date.today(), date.today() + timedelta(days=3)
    )

    assert result is False


def test_check_availability_invalid_dates():
    db = MagicMock()

    with pytest.raises(ValueError, match="End date must be after start date"):
        BookingService.check_availability(
            db, 1, date.today(), date.today()
        )


def test_create_booking_customer_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)
    user = SimpleNamespace(id=10)
    data = SimpleNamespace(car_id=1)

    with pytest.raises(ValueError, match="Customer profile not found"):
        BookingService.create(db, user, data)


def test_create_booking_car_not_found():
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    query = make_query()
    query.first.side_effect = [customer, None]
    db.query.return_value = query

    user = SimpleNamespace(id=10)
    data = SimpleNamespace(car_id=1)

    with pytest.raises(ValueError, match="Car not found"):
        BookingService.create(db, user, data)


def test_create_booking_car_unavailable():
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    car = SimpleNamespace(status="rented", rental_enabled=True)

    query = make_query()
    query.first.side_effect = [customer, car]
    db.query.return_value = query

    user = SimpleNamespace(id=10)
    data = SimpleNamespace(car_id=1)

    with pytest.raises(ValueError, match="not available for rental"):
        BookingService.create(db, user, data)


def test_get_booking_by_id():
    db = MagicMock()
    booking = SimpleNamespace(id=1)
    db.query.return_value = make_query(first=booking)

    assert BookingService.get_by_id(db, 1) == booking


def test_get_customer_bookings():
    db = MagicMock()
    bookings = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=bookings)

    assert BookingService.get_customer_bookings(db, 1) == bookings


def test_get_all_bookings():
    db = MagicMock()
    bookings = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=bookings)

    assert BookingService.get_all(db) == bookings


def test_get_branch_bookings():
    db = MagicMock()
    bookings = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_items=bookings)

    assert BookingService.get_branch_bookings(db, 1) == bookings


def test_update_booking_status_success():
    db = MagicMock()
    booking = SimpleNamespace(status="pending")

    result = BookingService.update_status(db, booking, "confirmed")

    assert result.status == "confirmed"
    db.commit.assert_called_once()


def test_update_booking_status_invalid():
    db = MagicMock()
    booking = SimpleNamespace(status="completed")

    with pytest.raises(ValueError, match="Cannot change booking"):
        BookingService.update_status(db, booking, "confirmed")


def test_cancel_booking_success():
    db = MagicMock()
    booking = SimpleNamespace(status="confirmed")

    result = BookingService.cancel_by_customer(db, booking)

    assert result.status == "cancelled"
    db.commit.assert_called_once()


def test_cancel_completed_booking():
    db = MagicMock()
    booking = SimpleNamespace(status="completed")

    with pytest.raises(ValueError, match="cannot be cancelled"):
        BookingService.cancel_by_customer(db, booking)
