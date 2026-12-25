from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BookingCreate(BaseModel):
    car_id: int = Field(gt=0)
    pickup_branch_id: int = Field(gt=0)

    start_date: date
    end_date: date

    notes: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date < date.today():
            raise ValueError("Booking start date cannot be in the past")

        if self.end_date <= self.start_date:
            raise ValueError("End date must be after start date")

        return self


class BookingStatusUpdate(BaseModel):
    status: Literal["confirmed", "cancelled"]


class BookingResponse(BaseModel):
    id: int
    booking_number: str

    customer_id: int
    car_id: int
    pickup_branch_id: int

    start_date: date
    end_date: date

    daily_rate: Decimal
    total_amount: Decimal

    status: Literal["pending", "confirmed", "completed", "cancelled"]

    notes: str | None = None

    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)