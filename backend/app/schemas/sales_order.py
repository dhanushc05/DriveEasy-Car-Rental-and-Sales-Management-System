
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


SalesStatus = Literal[
    "pending",
    "confirmed",
    "completed",
    "cancelled"
]


class SalesOrderCreate(BaseModel):
    customer_id: int
    car_id: int
    branch_id: int

    discount_amount: Decimal = Field(default=0, ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)

    order_date: date
    delivery_date: date | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.delivery_date and self.delivery_date < self.order_date:
            raise ValueError(
                "Delivery date cannot be before order date."
            )
        return self


class SalesOrderUpdate(BaseModel):
    discount_amount: Decimal | None = Field(default=None, ge=0)
    tax_amount: Decimal | None = Field(default=None, ge=0)
    delivery_date: date | None = None
    status: SalesStatus | None = None
    notes: str | None = None


class SalesOrderResponse(BaseModel):
    id: int
    order_number: str
    customer_id: int
    car_id: int
    branch_id: int

    sale_price: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal

    order_date: date
    delivery_date: date | None = None
    status: str

    notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
