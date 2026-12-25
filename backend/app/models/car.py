
from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    Date, DateTime, Numeric, ForeignKey, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, index=True)

    branch_id = Column(
        Integer,
        ForeignKey("branches.id"),
        nullable=False
    )

    brand = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    variant = Column(String(100), nullable=True)

    manufacturing_year = Column(Integer, nullable=False)
    registration_number = Column(String(30), unique=True, nullable=False)

    fuel_type = Column(String(30), nullable=False)
    transmission = Column(String(30), nullable=False)
    body_type = Column(String(50), nullable=True)

    seating_capacity = Column(Integer, nullable=False)
    mileage = Column(Numeric(8, 2), nullable=True)
    color = Column(String(50), nullable=True)

    price_per_day = Column(Numeric(10, 2), nullable=False)
    sale_price = Column(Numeric(12, 2), nullable=True)

    rental_enabled = Column(Boolean, default=True, nullable=False)
    sales_enabled = Column(Boolean, default=False, nullable=False)

    status = Column(
        String(30),
        default="available",
        nullable=False
    )

    description = Column(Text, nullable=True)
    image_url = Column(String(255), nullable=True)

    insurance_expiry_date = Column(Date, nullable=True)
    registration_expiry_date = Column(Date, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    branch = relationship("Branch")
