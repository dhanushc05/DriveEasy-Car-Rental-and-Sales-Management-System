
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer, ForeignKey("users.id"), nullable=True
    )

    recipient_email = Column(String(150), nullable=False)

    subject = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)

    notification_type = Column(
        String(50), nullable=False
    )

    status = Column(
        String(30), default="pending", nullable=False
    )

    sent_at = Column(DateTime(timezone=True), nullable=True)

    error_message = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    user = relationship("User")
