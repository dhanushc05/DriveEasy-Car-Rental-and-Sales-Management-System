
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.services.user_service import UserService


def test_register_new_user():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with patch(
        "app.services.user_service.hash_password",
        return_value="hashed_password"
    ):
        result = UserService.register(
            db=db,
            full_name="Test User",
            email="test_user_123@example.com",
            password="TestPassword123!"
        )

    assert result.full_name == "Test User"
    assert result.email == "test_user_123@example.com"
    assert result.hashed_password == "hashed_password"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_register_duplicate_email():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = (
        SimpleNamespace(email="existing@example.com")
    )

    with pytest.raises(ValueError, match="Email already registered"):
        UserService.register(
            db=db,
            full_name="Test User",
            email="existing@example.com",
            password="TestPassword123!"
        )

    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_authenticate_valid_user():
    user = SimpleNamespace(
        id=10,
        email="test@example.com",
        hashed_password="hashed_password",
        is_active=True
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user

    with patch(
        "app.services.user_service.verify_password",
        return_value=True
    ):
        result = UserService.authenticate(
            db=db,
            email="test@example.com",
            password="TestPassword123!"
        )

    assert result == user


def test_authenticate_invalid_password():
    user = SimpleNamespace(
        id=10,
        email="test@example.com",
        hashed_password="hashed_password",
        is_active=True
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user

    with patch(
        "app.services.user_service.verify_password",
        return_value=False
    ):
        result = UserService.authenticate(
            db=db,
            email="test@example.com",
            password="WrongPassword123!"
        )

    assert result is None


def test_authenticate_nonexistent_user():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    result = UserService.authenticate(
        db=db,
        email="unknown@example.com",
        password="TestPassword123!"
    )

    assert result is None


def test_authenticate_inactive_user():
    user = SimpleNamespace(
        id=10,
        email="inactive@example.com",
        hashed_password="hashed_password",
        is_active=False
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user

    with patch(
        "app.services.user_service.verify_password",
        return_value=True
    ):
        result = UserService.authenticate(
            db=db,
            email="inactive@example.com",
            password="TestPassword123!"
        )

    assert result is None
