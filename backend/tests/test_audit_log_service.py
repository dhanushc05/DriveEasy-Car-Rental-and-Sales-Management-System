
from unittest.mock import MagicMock

from app.services.audit_log_service import AuditLogService


def test_create_audit_log():
    db = MagicMock()

    result = AuditLogService.create_log(
        db=db,
        user_id=1,
        action="CREATE",
        entity_type="car",
        entity_id=10,
        description="Car created"
    )

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)


def test_get_all_audit_logs():
    db = MagicMock()

    AuditLogService.get_logs(db=db)

    db.query.assert_called_once()


def test_get_audit_logs_by_user():
    db = MagicMock()

    AuditLogService.get_logs(db=db, user_id=1)

    db.query.return_value.filter.assert_called_once()


def test_get_audit_logs_by_action():
    db = MagicMock()

    AuditLogService.get_logs(db=db, action="CREATE")

    db.query.return_value.filter.assert_called_once()


def test_get_audit_logs_by_entity_type():
    db = MagicMock()

    AuditLogService.get_logs(db=db, entity_type="car")

    db.query.return_value.filter.assert_called_once()
