
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class CarComparison(Base):
    __tablename__ = "car_comparisons"

    id = Column(Integer, primary_key=True, index=True)

    comparison_number = Column(
        String(30), unique=True, nullable=False, index=True
    )

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    title = Column(String(150), nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    customer = relationship("Customer")
