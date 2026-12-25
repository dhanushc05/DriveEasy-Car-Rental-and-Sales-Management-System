
from sqlalchemy import (
    Column, Integer, String, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Damage(Base):
    __tablename__ = "damages"

    id = Column(Integer, primary_key=True, index=True)

    inspection_id = Column(
        Integer, ForeignKey("inspections.id"), nullable=False
    )

    damage_type = Column(String(100), nullable=False)
    damage_location = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)
    severity = Column(String(30), default="minor", nullable=False)

    repair_cost = Column(Numeric(10, 2), default=0, nullable=False)

    status = Column(String(30), default="reported", nullable=False)

    reported_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    resolved_at = Column(DateTime(timezone=True), nullable=True)

    inspection = relationship("Inspection")
