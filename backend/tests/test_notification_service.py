from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.notification_service import NotificationService


def make_data(**overrides):
    values = {
        "user_id": None,
        "recipient_email": "test@example.com",
        "subject": "Test notification",
        "message": "Test message",
        "notification_type": "email",
    }
    values.update(overrides)

    return SimpleNamespace(**values)


def make_query(result=None):
    query = MagicMock()
    query.filter.return_value = query
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.first.return_value = result
    query.all.return_value = result if isinstance(result, list) else []
    return query


def test_create_notification_success():
    db = MagicMock()

    result = NotificationService.create_notification(
        db, make_data()
    )

    assert result.status == "pending"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_create_notification_user_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    with pytest.raises(ValueError, match="User not found"):
        NotificationService.create_notification(
            db, make_data(user_id=99)
        )


def test_create_notification_with_valid_user():
    db = MagicMock()
    user = SimpleNamespace(id=1)
    db.query.return_value = make_query(user)

    result = NotificationService.create_notification(
        db, make_data(user_id=1)
    )

    assert result.user_id == 1
    assert result.status == "pending"


def test_create_notification_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        NotificationService.create_notification(
            db, make_data()
        )

    db.rollback.assert_called_once()


def test_get_by_id_success():
    db = MagicMock()
    notification = SimpleNamespace(id=1)
    db.query.return_value = make_query(notification)

    result = NotificationService.get_by_id(db, 1)

    assert result == notification


def test_get_by_id_not_found():
    db = MagicMock()
    db.query.return_value = make_query(None)

    result = NotificationService.get_by_id(db, 99)

    assert result is None


def test_get_user_notifications():
    db = MagicMock()
    notifications = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
    query = make_query(notifications)
    db.query.return_value = query

    result = NotificationService.get_user_notifications(db, 1)

    assert result == notifications
    query.filter.assert_called_once()


def test_get_all_notifications():
    db = MagicMock()
    notifications = [SimpleNamespace(id=1)]
    query = make_query(notifications)
    db.query.return_value = query

    result = NotificationService.get_all(db, skip=0, limit=10)

    assert result == notifications
    query.offset.assert_called_once_with(0)
    query.limit.assert_called_once_with(10)


def test_update_status_sent():
    db = MagicMock()
    notification = SimpleNamespace(
        status="pending",
        sent_at=None
    )

    result = NotificationService.update_status(
        db, notification, "sent"
    )

    assert result.status == "sent"
    assert result.sent_at is not None
    db.commit.assert_called_once()


def test_update_status_pending():
    db = MagicMock()
    notification = SimpleNamespace(
        status="sent",
        sent_at=None
    )

    result = NotificationService.update_status(
        db, notification, "pending"
    )

    assert result.status == "pending"
    db.commit.assert_called_once()


def test_update_status_failed():
    db = MagicMock()
    notification = SimpleNamespace(
        status="pending",
        sent_at=None
    )

    result = NotificationService.update_status(
        db, notification, "failed"
    )

    assert result.status == "failed"


def test_update_status_invalid():
    db = MagicMock()
    notification = SimpleNamespace(status="pending")

    with pytest.raises(ValueError, match="Invalid notification status"):
        NotificationService.update_status(
            db, notification, "invalid"
        )

    db.commit.assert_not_called()


def test_update_status_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")
    notification = SimpleNamespace(
        status="pending",
        sent_at=None
    )

    with pytest.raises(Exception, match="Database error"):
        NotificationService.update_status(
            db, notification, "sent"
        )

    db.rollback.assert_called_once()


def test_delete_notification_success():
    db = MagicMock()
    notification = SimpleNamespace(id=1)

    result = NotificationService.delete_notification(
        db, notification
    )

    assert result is True
    db.delete.assert_called_once_with(notification)
    db.commit.assert_called_once()


def test_delete_notification_rollback():
    db = MagicMock()
    db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        NotificationService.delete_notification(
            db, SimpleNamespace(id=1)
        )

    db.rollback.assert_called_once()