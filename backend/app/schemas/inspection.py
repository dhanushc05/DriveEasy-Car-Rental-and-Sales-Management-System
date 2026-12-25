from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class InspectionCreate(BaseModel):
    car_id: int
    rental_id: int
    inspection_type: Literal["pickup", "return"]
    odometer_reading: Decimal = Field(ge=0)
    fuel_level: str = Field(min_length=1, max_length=30)
    exterior_condition: str = Field(min_length=1, max_length=100)
    interior_condition: str = Field(min_length=1, max_length=100)
    notes: str | None = None


class InspectionUpdate(BaseModel):
    odometer_reading: Decimal | None = Field(default=None, ge=0)
    fuel_level: str | None = Field(default=None, max_length=30)
    exterior_condition: str | None = Field(default=None, max_length=100)
    interior_condition: str | None = Field(default=None, max_length=100)
    notes: str | None = None
    status: Literal["completed", "review_required"] | None = None


class InspectionResponse(BaseModel):
    id: int
    inspection_number: str
    car_id: int
    rental_id: int | None = None
    staff_id: int | None = None
    inspection_type: str
    inspection_date: datetime | None = None
    odometer_reading: Decimal | None = None
    fuel_level: str | None = None
    exterior_condition: str | None = None
    interior_condition: str | None = None
    notes: str | None = None
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)