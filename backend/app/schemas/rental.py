from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


FuelLevel = Literal[
    "empty",
    "quarter",
    "half",
    "three_quarters",
    "full"
]


class RentalStart(BaseModel):
    booking_id: int = Field(gt=0)

    starting_odometer: Decimal | None = Field(
        default=None,
        ge=0
    )

    fuel_level_at_pickup: FuelLevel | None = None


class RentalReturn(BaseModel):
    ending_odometer: Decimal = Field(ge=0)

    fuel_level_at_return: FuelLevel | None = None

    additional_charges: Decimal = Field(
        default=Decimal("0.00"),
        ge=0
    )

    return_notes: str | None = Field(
        default=None,
        max_length=500
    )


class RentalResponse(BaseModel):
    id: int
    rental_number: str
    booking_id: int

    actual_pickup_date: datetime | None = None
    expected_return_date: date
    actual_return_date: datetime | None = None

    starting_odometer: Decimal | None = None
    ending_odometer: Decimal | None = None

    fuel_level_at_pickup: FuelLevel | None = None
    fuel_level_at_return: FuelLevel | None = None

    additional_charges: Decimal = Field(ge=0)
    late_return_charges: Decimal = Field(ge=0)

    status: Literal["active", "completed"]

    return_notes: str | None = None

    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)