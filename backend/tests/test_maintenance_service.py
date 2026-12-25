from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.services.maintenance_service import MaintenanceService


def make_user(role="admin"):
    return SimpleNamespace(role=role)


def make_data(**overrides):
    values = {
        "car_id": 1,
        "status": "scheduled",
        "service_date": date.today(),
        "next_service_date": date.today() + timedelta(days=30),
    }
    values.update(overrides)

    return SimpleNamespace(
        model_dump=lambda **kwargs: values.copy(),
        **values
    )


def make_query(result=None):
    query = MagicMock()
    query.filter.return_value = query
    query.first.return_value = result
    return query


def test_check_permission_admin():
    MaintenanceService._check_permission(make_user("admin"))


def test_check_permission_staff():
    MaintenanceService._check_permission(make_user("staff"))


def test_check_permission_customer():
    with pytest.raises(HTTPException) as exc:
        MaintenanceService._check_permission(make_user("customer"))

    assert exc.value.status_code == 403


def test_create_car_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.create(
            db, make_data(), make_user()
        )

    assert exc.value.status_code == 404


def test_create_invalid_status():
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.create(
            db, make_data(status="invalid"), make_user()
        )

    assert exc.value.status_code == 400


def test_create_invalid_service_dates():
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    data = make_data(
        service_date=date.today(),
        next_service_date=date.today() - timedelta(days=1)
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.create(db, data, make_user())

    assert exc.value.status_code == 400


def test_create_success(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    expected = SimpleNamespace(id=1)

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.create",
        lambda db, data: expected
    )

    result = MaintenanceService.create(
        db, make_data(), make_user()
    )

    assert result == expected


def test_create_completed_sets_completed_at(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    captured = {}

    def fake_create(db, data):
        captured.update(data)
        return SimpleNamespace(id=1)

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.create",
        fake_create
    )

    MaintenanceService.create(
        db, make_data(status="completed"), make_user()
    )

    assert captured["completed_at"] is not None


def test_create_in_progress_booking_conflict(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    def conflict(db, car_id):
        raise HTTPException(status_code=409, detail="Booking conflict")

    monkeypatch.setattr(
        MaintenanceService,
        "_check_booking_conflict",
        conflict
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.create(
            db, make_data(status="in_progress"), make_user()
        )

    assert exc.value.status_code == 409


def test_create_in_progress_car_not_available(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="booked")
    db.query.return_value = make_query(car)

    monkeypatch.setattr(
        MaintenanceService,
        "_check_booking_conflict",
        lambda db, car_id: None
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.create(
            db, make_data(status="in_progress"), make_user()
        )

    assert exc.value.status_code == 409


def test_create_in_progress_success(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    monkeypatch.setattr(
        MaintenanceService,
        "_check_booking_conflict",
        lambda db, car_id: None
    )

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.create",
        lambda db, data: SimpleNamespace(id=1)
    )

    MaintenanceService.create(
        db, make_data(status="in_progress"), make_user()
    )

    assert car.status == "maintenance"


def test_get_all_success(monkeypatch):
    db = MagicMock()
    expected = [SimpleNamespace(id=1)]

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.get_all",
        lambda db, skip, limit: expected
    )

    result = MaintenanceService.get_all(db, make_user(), 0, 10)

    assert result == expected


def test_get_by_id_not_found(monkeypatch):
    db = MagicMock()

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.get_by_id",
        lambda db, maintenance_id: None
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.get_by_id(db, 99, make_user())

    assert exc.value.status_code == 404


def test_get_by_id_success(monkeypatch):
    db = MagicMock()
    expected = SimpleNamespace(id=1)

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.get_by_id",
        lambda db, maintenance_id: expected
    )

    assert MaintenanceService.get_by_id(db, 1, make_user()) == expected


def test_update_invalid_status(monkeypatch):
    db = MagicMock()
    maintenance = SimpleNamespace(
        id=1,
        car_id=1,
        status="scheduled",
        service_date=date.today(),
        next_service_date=None
    )

    monkeypatch.setattr(
        MaintenanceService,
        "get_by_id",
        lambda *args: maintenance
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"status": "invalid"}
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.update(db, 1, data, make_user())

    assert exc.value.status_code == 400


def test_update_car_not_found(monkeypatch):
    db = MagicMock()
    db.query.return_value = make_query(None)

    maintenance = SimpleNamespace(
        id=1,
        car_id=1,
        status="scheduled",
        service_date=date.today(),
        next_service_date=None
    )

    monkeypatch.setattr(
        MaintenanceService,
        "get_by_id",
        lambda *args: maintenance
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"status": "completed"}
    )

    with pytest.raises(HTTPException) as exc:
        MaintenanceService.update(db, 1, data, make_user())

    assert exc.value.status_code == 404


def test_update_success(monkeypatch):
    db = MagicMock()
    car = SimpleNamespace(id=1, status="available")
    db.query.return_value = make_query(car)

    maintenance = SimpleNamespace(
        id=1,
        car_id=1,
        status="scheduled",
        service_date=date.today(),
        next_service_date=None
    )

    monkeypatch.setattr(
        MaintenanceService,
        "get_by_id",
        lambda *args: maintenance
    )

    expected = SimpleNamespace(id=1, status="completed")

    monkeypatch.setattr(
        "app.services.maintenance_service.MaintenanceRepository.update",
        lambda db, maintenance, data: expected
    )

    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"status": "completed"}
    )

    result = MaintenanceService.update(db, 1, data, make_user())

    assert result == expected