
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, ForeignKey, Text, CheckConstraint, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "end_date > start_date",
            name="check_booking_dates"
        ),
        CheckConstraint(
            "total_amount >= 0",
            name="check_booking_amount"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    booking_number = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    car_id = Column(
        Integer,
        ForeignKey("cars.id"),
        nullable=False
    )

    pickup_branch_id = Column(
        Integer,
        ForeignKey("branches.id"),
        nullable=False
    )

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    daily_rate = Column(Numeric(10, 2), nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    customer = relationship("Customer")
    car = relationship("Car")
    pickup_branch = relationship("Branch")
