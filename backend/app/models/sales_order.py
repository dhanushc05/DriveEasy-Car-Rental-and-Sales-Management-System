
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=False
    )

    branch_id = Column(
        Integer, ForeignKey("branches.id"), nullable=False
    )

    sale_price = Column(Numeric(12, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0, nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0, nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)

    order_date = Column(Date, nullable=False)
    delivery_date = Column(Date, nullable=True)

    status = Column(String(30), default="pending", nullable=False)

    notes = Column(Text, nullable=True)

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
    branch = relationship("Branch")
