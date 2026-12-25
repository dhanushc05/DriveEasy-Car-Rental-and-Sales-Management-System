from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Numeric,
    Boolean,
    func
)

from app.database import Base


class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    code = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    description = Column(
        String(255),
        nullable=True
    )

    discount_type = Column(
        String(20),
        nullable=False
    )

    discount_value = Column(
        Numeric(10, 2),
        nullable=False
    )

    minimum_order_amount = Column(
        Numeric(12, 2),
        default=0,
        nullable=False
    )

    maximum_discount_amount = Column(
        Numeric(12, 2),
        nullable=True
    )

    start_date = Column(
        Date,
        nullable=False
    )

    expiry_date = Column(
        Date,
        nullable=False
    )

    usage_limit = Column(
        Integer,
        nullable=True
    )

    usage_limit_per_customer = Column(
        Integer,
        default=1,
        nullable=False
    )

    used_count = Column(
        Integer,
        default=0,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )