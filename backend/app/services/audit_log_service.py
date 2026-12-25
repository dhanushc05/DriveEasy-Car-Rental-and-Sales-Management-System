
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogService:

    @staticmethod
    def create_log(
        db: Session,
        user_id: int = None,
        action: str = None,
        entity_type: str = None,
        entity_id: int = None,
        old_values: dict = None,
        new_values: dict = None,
        ip_address: str = None,
        description: str = None
    ):
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            description=description
        )

        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)

        return audit_log

    @staticmethod
    def get_logs(
        db: Session,
        user_id: int = None,
        action: str = None,
        entity_type: str = None,
        limit: int = 50
    ):
        query = db.query(AuditLog)

        if user_id is not None:
            query = query.filter(AuditLog.user_id == user_id)

        if action:
            query = query.filter(AuditLog.action == action)

        if entity_type:
            query = query.filter(
                AuditLog.entity_type == entity_type
            )

        return query.order_by(
            AuditLog.created_at.desc()
        ).limit(limit).all()
