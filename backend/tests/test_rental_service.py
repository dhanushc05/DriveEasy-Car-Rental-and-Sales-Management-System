from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.services.rental_service import RentalService


def make_query(first=None, all_data=None):
    query = MagicMock()
    query.filter.return_value = query
    query.with_for_update.return_value = query
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.join.return_value = query
    query.first.return_value = first
    query.all.return_value = all_data or []
    return query


def make_user(role="admin", user_id=1):
    return SimpleNamespace(id=user_id, role=role)


def test_get_staff_branch_success():
    db = MagicMock()
    staff = SimpleNamespace(branch_id=5)
    db.query.return_value = make_query(first=staff)

    assert RentalService.get_staff_branch(db, make_user("staff")) == 5


def test_get_staff_branch_missing_staff():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(ValueError, match="branch assignment"):
        RentalService.get_staff_branch(db, make_user("staff"))


def test_start_rental_booking_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    data = SimpleNamespace(booking_id=1)

    with pytest.raises(ValueError, match="Booking not found"):
        RentalService.start_rental(db, make_user(), data)


def test_start_rental_rejects_unconfirmed_booking():
    db = MagicMock()
    booking = SimpleNamespace(status="pending")
    db.query.return_value = make_query(first=booking)

    with pytest.raises(ValueError, match="confirmed bookings"):
        RentalService.start_rental(
            db, make_user(), SimpleNamespace(booking_id=1)
        )


def test_start_rental_rejects_future_pickup_date():
    db = MagicMock()
    booking = SimpleNamespace(
        status="confirmed",
        start_date=datetime.now().date() + timedelta(days=2),
    )
    db.query.return_value = make_query(first=booking)

    with pytest.raises(ValueError, match="pickup date"):
        RentalService.start_rental(
            db, make_user(), SimpleNamespace(booking_id=1)
        )


def test_start_rental_rejects_existing_rental():
    db = MagicMock()
    booking = SimpleNamespace(
        id=1,
        status="confirmed",
        start_date=datetime.now().date(),
    )

    db.query.side_effect = [
        make_query(first=booking),
        make_query(first=SimpleNamespace(id=10)),
    ]

    with pytest.raises(ValueError, match="already exists"):
        RentalService.start_rental(
            db, make_user(), SimpleNamespace(booking_id=1)
        )


def test_start_rental_rejects_unavailable_car():
    db = MagicMock()
    booking = SimpleNamespace(
        id=1,
        status="confirmed",
        start_date=datetime.now().date(),
        car_id=2,
    )

    car = SimpleNamespace(status="rented")

    db.query.side_effect = [
        make_query(first=booking),
        make_query(first=None),
        make_query(first=car),
    ]

    with pytest.raises(ValueError, match="not currently available"):
        RentalService.start_rental(
            db, make_user(), SimpleNamespace(booking_id=1)
        )


def test_start_rental_rejects_negative_odometer():
    db = MagicMock()
    booking = SimpleNamespace(
        id=1,
        status="confirmed",
        start_date=datetime.now().date(),
        car_id=2,
    )
    car = SimpleNamespace(status="available")

    db.query.side_effect = [
        make_query(first=booking),
        make_query(first=None),
        make_query(first=car),
    ]

    data = SimpleNamespace(
        booking_id=1,
        starting_odometer=-10,
    )

    with pytest.raises(ValueError, match="cannot be negative"):
        RentalService.start_rental(db, make_user(), data)


def test_start_rental_success():
    db = MagicMock()

    booking = SimpleNamespace(
        id=1,
        status="confirmed",
        start_date=datetime.now().date(),
        end_date=datetime.now().date() + timedelta(days=3),
        car_id=2,
    )
    car = SimpleNamespace(status="available")

    db.query.side_effect = [
        make_query(first=booking),
        make_query(first=None),
        make_query(first=car),
    ]

    data = SimpleNamespace(
        booking_id=1,
        starting_odometer=10000,
        fuel_level_at_pickup="full",
    )

    result = RentalService.start_rental(db, make_user(), data)

    assert result.status == "active"
    assert car.status == "rented"
    db.add.assert_called_once_with(result)
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_return_rental_not_found():
    db = MagicMock()
    db.query.return_value = make_query(first=None)

    with pytest.raises(ValueError, match="Rental not found"):
        RentalService.return_rental(
            db, make_user(), 1,
            SimpleNamespace(ending_odometer=100)
        )


def test_return_rental_rejects_non_active_rental():
    db = MagicMock()
    rental = SimpleNamespace(status="completed")
    db.query.return_value = make_query(first=rental)

    with pytest.raises(ValueError, match="Only active rentals"):
        RentalService.return_rental(
            db, make_user(), 1,
            SimpleNamespace(ending_odometer=100)
        )


def test_return_rental_rejects_lower_odometer():
    db = MagicMock()

    rental = SimpleNamespace(
        status="active",
        booking_id=1,
        starting_odometer=1000,
    )
    booking = SimpleNamespace(pickup_branch_id=1)

    db.query.side_effect = [
        make_query(first=rental),
        make_query(first=booking),
    ]

    with pytest.raises(ValueError, match="Ending odometer"):
        RentalService.return_rental(
            db, make_user(), 1,
            SimpleNamespace(ending_odometer=900)
        )


def test_return_rental_success():
    db = MagicMock()

    rental = SimpleNamespace(
        id=1,
        status="active",
        booking_id=2,
        starting_odometer=1000,
        expected_return_date=datetime.now(timezone.utc).date()
        + timedelta(days=5),
    )

    booking = SimpleNamespace(
        id=2,
        car_id=3,
        daily_rate=Decimal("100"),
        status="confirmed",
    )

    car = SimpleNamespace(status="rented")

    db.query.side_effect = [
        make_query(first=rental),
        make_query(first=booking),
        make_query(first=car),
    ]

    data = SimpleNamespace(
        ending_odometer=1200,
        fuel_level_at_return="half",
        additional_charges=Decimal("50"),
        return_notes="Returned in good condition",
    )

    result = RentalService.return_rental(
        db, make_user(), 1, data
    )

    assert result.status == "completed"
    assert booking.status == "completed"
    assert car.status == "available"
    assert result.late_return_charges == Decimal("0")
    db.commit.assert_called_once()


def test_get_by_id():
    db = MagicMock()
    rental = SimpleNamespace(id=1)
    db.query.return_value = make_query(first=rental)

    assert RentalService.get_by_id(db, 1) == rental


def test_get_all():
    db = MagicMock()
    rentals = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
    db.query.return_value = make_query(all_data=rentals)

    assert RentalService.get_all(db) == rentals


def test_get_customer_rentals():
    db = MagicMock()
    rentals = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_data=rentals)

    assert RentalService.get_customer_rentals(db, 1) == rentals


def test_get_branch_rentals():
    db = MagicMock()
    rentals = [SimpleNamespace(id=1)]
    db.query.return_value = make_query(all_data=rentals)

    assert RentalService.get_branch_rentals(db, 5) == rentals