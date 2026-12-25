
from sqlalchemy import (
    Column, Integer, String, Date, DateTime,
    Numeric, Boolean, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class PricingRule(Base):
    __tablename__ = "pricing_rules"

    id = Column(Integer, primary_key=True, index=True)

    rule_name = Column(String(150), nullable=False)

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=True
    )

    branch_id = Column(
        Integer, ForeignKey("branches.id"), nullable=True
    )

    pricing_type = Column(String(30), nullable=False)

    adjustment_value = Column(Numeric(10, 2), nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    priority = Column(Integer, default=1, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    description = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    car = relationship("Car")
    branch = relationship("Branch")
