
from sqlalchemy import (
    Column, Integer, DateTime, Numeric,
    ForeignKey, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class CouponRedemption(Base):
    __tablename__ = "coupon_redemptions"

    id = Column(Integer, primary_key=True, index=True)

    coupon_id = Column(
        Integer, ForeignKey("coupons.id"), nullable=False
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

    discount_amount = Column(Numeric(10, 2), nullable=False)

    redeemed_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )

    coupon = relationship("Coupon")
    customer = relationship("Customer")
    booking = relationship("Booking")
    sales_order = relationship("SalesOrder")
