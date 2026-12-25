
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.user import User


class NotificationService:

    @staticmethod
    def create_notification(db: Session, data):
        if data.user_id is not None:
            user = db.query(User).filter(
                User.id == data.user_id
            ).first()

            if user is None:
                raise ValueError("User not found")

        notification = Notification(
            user_id=data.user_id,
            recipient_email=data.recipient_email,
            subject=data.subject,
            message=data.message,
            notification_type=data.notification_type,
            status="pending"
        )

        try:
            db.add(notification)
            db.commit()
            db.refresh(notification)
            return notification
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(db: Session, notification_id: int):
        return db.query(Notification).filter(
            Notification.id == notification_id
        ).first()

    @staticmethod
    def get_user_notifications(db: Session, user_id: int):
        return db.query(Notification).filter(
            Notification.user_id == user_id
        ).order_by(
            Notification.created_at.desc()
        ).all()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Notification).order_by(
            Notification.created_at.desc()
        ).offset(skip).limit(limit).all()

    @staticmethod
    def update_status(
        db: Session,
        notification: Notification,
        new_status: str
    ):
        allowed_statuses = ["pending", "sent", "failed"]

        if new_status not in allowed_statuses:
            raise ValueError("Invalid notification status")

        notification.status = new_status

        if new_status == "sent":
            notification.sent_at = datetime.now(timezone.utc)

        try:
            db.commit()
            db.refresh(notification)
            return notification
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete_notification(
        db: Session,
        notification: Notification
    ):
        try:
            db.delete(notification)
            db.commit()
            return True
        except Exception:
            db.rollback()
            raise
