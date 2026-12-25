
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CouponRedemptionCreate(BaseModel):
    coupon_id: int
    customer_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None
    discount_amount: Decimal = Field(ge=0)


class CouponRedemptionResponse(BaseModel):
    id: int
    coupon_id: int
    customer_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None
    discount_amount: Decimal
    redeemed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
