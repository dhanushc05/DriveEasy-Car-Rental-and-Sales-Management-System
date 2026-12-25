
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)

    invoice_number = Column(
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

    payment_id = Column(
        Integer, ForeignKey("payments.id"), nullable=True
    )

    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=True)

    subtotal = Column(Numeric(12, 2), nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0, nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0, nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)

    status = Column(String(30), default="unpaid", nullable=False)

    pdf_path = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    customer = relationship("Customer")
    booking = relationship("Booking")
    sales_order = relationship("SalesOrder")
    payment = relationship("Payment")
