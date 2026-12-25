
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text, JSON, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer, ForeignKey("users.id"), nullable=True
    )

    action = Column(String(100), nullable=False)

    entity_type = Column(String(100), nullable=False)
    entity_id = Column(Integer, nullable=True)

    old_values = Column(JSON, nullable=True)
    new_values = Column(JSON, nullable=True)

    ip_address = Column(String(45), nullable=True)

    description = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    user = relationship("User")
