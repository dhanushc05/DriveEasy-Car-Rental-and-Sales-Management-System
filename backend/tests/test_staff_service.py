
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.services.staff_service import StaffService


def make_staff_data(branch_id=1):
    return SimpleNamespace(
        full_name="Test Staff",
        email="TEST@EXAMPLE.COM",
        password="Password123!",
        employee_id="EMP001",
        branch_id=branch_id,
        designation="Manager",
        phone="9876543210"
    )


def test_create_staff_success():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        None, None, SimpleNamespace(id=1)
    ]

    with patch(
        "app.services.staff_service.hash_password",
        return_value="hashed_password"
    ):
        result = StaffService.create_staff(db, make_staff_data())

    assert result.employee_id == "EMP001"
    db.add.assert_called()
    db.flush.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_create_staff_duplicate_email():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = object()

    with pytest.raises(ValueError, match="Email address is already registered"):
        StaffService.create_staff(db, make_staff_data())

    db.add.assert_not_called()


def test_create_staff_duplicate_employee_id():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        None, object()
    ]

    with pytest.raises(ValueError, match="Employee ID already exists"):
        StaffService.create_staff(db, make_staff_data())

    db.add.assert_not_called()


def test_create_staff_branch_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        None, None, None
    ]

    with pytest.raises(ValueError, match="Branch not found"):
        StaffService.create_staff(db, make_staff_data())

    db.add.assert_not_called()


def test_create_staff_without_branch():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        None, None
    ]

    with patch(
        "app.services.staff_service.hash_password",
        return_value="hashed_password"
    ):
        result = StaffService.create_staff(
            db, make_staff_data(branch_id=None)
        )

    assert result.branch_id is None
    db.commit.assert_called_once()


def test_get_all_staff():
    db = MagicMock()

    StaffService.get_all(db, skip=0, limit=10)

    db.query.return_value.offset.return_value.limit.return_value.all.assert_called_once()


def test_get_staff_by_id():
    db = MagicMock()

    StaffService.get_by_id(db, staff_id=1)

    db.query.return_value.filter.return_value.first.assert_called_once()


def test_get_staff_by_user_id():
    db = MagicMock()

    StaffService.get_by_user_id(db, user_id=1)

    db.query.return_value.filter.return_value.first.assert_called_once()


def test_update_admin_staff():
    db = MagicMock()

    staff = SimpleNamespace(
        designation="Employee",
        phone="1111111111",
        user=SimpleNamespace(full_name="Old Name", is_active=True)
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "designation": "Manager",
            "full_name": "New Name",
            "is_active": False
        }
    )

    result = StaffService.update_admin(db, staff, data)

    assert result.designation == "Manager"
    assert result.user.full_name == "New Name"
    assert result.user.is_active is False
    db.commit.assert_called_once()


def test_update_self_staff():
    db = MagicMock()

    staff = SimpleNamespace(
        designation="Employee",
        phone="1111111111"
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "designation": "Supervisor",
            "phone": "9999999999"
        }
    )

    result = StaffService.update_self(db, staff, data)

    assert result.designation == "Supervisor"
    assert result.phone == "9999999999"
    db.commit.assert_called_once()
