
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, JSON, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=True
    )

    preferences = Column(JSON, nullable=False)

    recommended_car_ids = Column(JSON, nullable=False)

    recommendation_type = Column(
        String(50), default="rule_based", nullable=False
    )

    explanation = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    customer = relationship("Customer")
