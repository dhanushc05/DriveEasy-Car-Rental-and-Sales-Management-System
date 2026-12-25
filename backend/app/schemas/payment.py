
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator


class PaymentCreate(BaseModel):
    booking_id: int | None = None
    sales_order_id: int | None = None

    payment_method: Literal["razorpay"] = "razorpay"

    @model_validator(mode="after")
    def validate_payment_reference(self):
        if (self.booking_id is None) == (self.sales_order_id is None):
            raise ValueError(
                "Provide exactly one of booking_id or sales_order_id."
            )
        return self


class PaymentVerify(BaseModel):
    payment_id: int
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class PaymentResponse(BaseModel):
    id: int
    payment_number: str
    customer_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None
    amount: Decimal
    payment_type: str
    payment_method: str | None = None
    transaction_id: str | None = None
    gateway_order_id: str | None = None
    gateway_payment_id: str | None = None
    status: str
    paid_at: datetime | None = None
    failure_reason: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class PaymentOrderResponse(BaseModel):
    payment: PaymentResponse
    razorpay_key_id: str
    razorpay_order_id: str
    amount: int
    currency: str = "INR"
