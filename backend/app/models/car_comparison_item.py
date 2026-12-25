
from sqlalchemy import (
    Column, Integer, DateTime, ForeignKey, UniqueConstraint, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class CarComparisonItem(Base):
    __tablename__ = "car_comparison_items"

    __table_args__ = (
        UniqueConstraint(
            "comparison_id",
            "car_id",
            name="unique_comparison_car"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    comparison_id = Column(
        Integer,
        ForeignKey("car_comparisons.id", ondelete="CASCADE"),
        nullable=False
    )

    car_id = Column(
        Integer, ForeignKey("cars.id"), nullable=False
    )

    added_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    comparison = relationship("CarComparison")
    car = relationship("Car")
