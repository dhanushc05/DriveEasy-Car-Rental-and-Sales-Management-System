
from sqlalchemy import (
    Column, Integer, String, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Inspection(Base):
    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, index=True)

    inspection_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=False
    )

    rental_id = Column(
        Integer, ForeignKey("rentals.id"), nullable=True
    )

    staff_id = Column(
        Integer, ForeignKey("staff.id"), nullable=True
    )

    inspection_type = Column(String(30), nullable=False)
    inspection_date = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    odometer_reading = Column(Numeric(10, 2), nullable=True)
    fuel_level = Column(String(30), nullable=True)

    exterior_condition = Column(String(100), nullable=True)
    interior_condition = Column(String(100), nullable=True)

    notes = Column(Text, nullable=True)
    status = Column(String(30), default="completed", nullable=False)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    car = relationship("Car")
    rental = relationship("Rental")
    staff = relationship("Staff")
