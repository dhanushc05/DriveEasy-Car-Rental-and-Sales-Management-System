
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text, CheckConstraint, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Review(Base):
    __tablename__ = "reviews"

    __table_args__ = (
        CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="check_review_rating"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=False
    )

    booking_id = Column(
        Integer, ForeignKey("bookings.id"), nullable=True
    )

    sales_order_id = Column(
        Integer, ForeignKey("sales_orders.id"), nullable=True
    )

    rating = Column(Integer, nullable=False)
    title = Column(String(150), nullable=True)
    comment = Column(Text, nullable=True)

    status = Column(String(30), default="pending", nullable=False)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    customer = relationship("Customer")
    car = relationship("Car")
    booking = relationship("Booking")
    sales_order = relationship("SalesOrder")
