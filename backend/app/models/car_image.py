
from sqlalchemy import (
    Column, Integer, String, Boolean,
    DateTime, ForeignKey, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class CarImage(Base):
    __tablename__ = "car_images"

    id = Column(Integer, primary_key=True, index=True)

    car_id = Column(
        Integer, ForeignKey("cars.id", ondelete="CASCADE"),
        nullable=False
    )

    image_url = Column(String(255), nullable=False)

    is_primary = Column(Boolean, default=False, nullable=False)

    display_order = Column(Integer, default=0, nullable=False)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    car = relationship("Car")
