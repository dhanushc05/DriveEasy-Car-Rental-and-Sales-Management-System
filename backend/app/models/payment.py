
from sqlalchemy import (
    Column, Integer, String, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    payment_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    booking_id = Column(
        Integer, ForeignKey("bookings.id"), nullable=True
    )

    sales_order_id = Column(
        Integer, ForeignKey("sales_orders.id"), nullable=True
    )

    amount = Column(Numeric(12, 2), nullable=False)

    payment_type = Column(String(30), nullable=False)
    payment_method = Column(String(30), nullable=True)

    transaction_id = Column(String(150), nullable=True, unique=True)

    gateway_order_id = Column(String(150), nullable=True)
    gateway_payment_id = Column(String(150), nullable=True)

    status = Column(String(30), default="pending", nullable=False)

    paid_at = Column(DateTime(timezone=True), nullable=True)

    failure_reason = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    customer = relationship("Customer")
    booking = relationship("Booking")
    sales_order = relationship("SalesOrder")
