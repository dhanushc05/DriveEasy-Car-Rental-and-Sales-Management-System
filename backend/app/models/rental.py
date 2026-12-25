
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Rental(Base):
    __tablename__ = "rentals"

    id = Column(Integer, primary_key=True, index=True)

    rental_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    booking_id = Column(
        Integer, ForeignKey("bookings.id"), unique=True, nullable=False
    )

    actual_pickup_date = Column(DateTime(timezone=True), nullable=True)
    expected_return_date = Column(Date, nullable=False)
    actual_return_date = Column(DateTime(timezone=True), nullable=True)

    starting_odometer = Column(Numeric(10, 2), nullable=True)
    ending_odometer = Column(Numeric(10, 2), nullable=True)

    fuel_level_at_pickup = Column(String(30), nullable=True)
    fuel_level_at_return = Column(String(30), nullable=True)

    additional_charges = Column(Numeric(10, 2), default=0, nullable=False)
    late_return_charges = Column(Numeric(10, 2), default=0, nullable=False)

    status = Column(String(30), default="active", nullable=False)
    return_notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    booking = relationship("Booking")
