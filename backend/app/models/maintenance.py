
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Maintenance(Base):
    __tablename__ = "maintenance"

    id = Column(Integer, primary_key=True, index=True)

    maintenance_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=False
    )

    maintenance_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    service_provider = Column(String(150), nullable=True)

    service_date = Column(Date, nullable=False)
    next_service_date = Column(Date, nullable=True)

    odometer_reading = Column(Numeric(10, 2), nullable=True)

    cost = Column(Numeric(12, 2), default=0, nullable=False)

    status = Column(String(30), default="scheduled", nullable=False)

    completed_at = Column(DateTime(timezone=True), nullable=True)

    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    car = relationship("Car")
