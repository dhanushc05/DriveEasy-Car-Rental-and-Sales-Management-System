
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


MaintenanceStatus = Literal[
    "scheduled",
    "in_progress",
    "completed",
    "cancelled"
]


class MaintenanceCreate(BaseModel):
    car_id: int
    maintenance_type: str = Field(min_length=1, max_length=100)
    description: str | None = None
    service_provider: str | None = None
    service_date: date
    next_service_date: date | None = None
    odometer_reading: Decimal | None = Field(default=None, ge=0)
    cost: Decimal = Field(default=0, ge=0)
    status: MaintenanceStatus = "scheduled"
    notes: str | None = None

    @model_validator(mode="after")
    def validate_service_dates(self):
        if (
            self.next_service_date
            and self.next_service_date < self.service_date
        ):
            raise ValueError(
                "Next service date cannot be before service date."
            )
        return self


class MaintenanceUpdate(BaseModel):
    maintenance_type: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    description: str | None = None
    service_provider: str | None = None
    service_date: date | None = None
    next_service_date: date | None = None
    odometer_reading: Decimal | None = Field(default=None, ge=0)
    cost: Decimal | None = Field(default=None, ge=0)
    status: MaintenanceStatus | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_service_dates(self):
        if (
            self.service_date
            and self.next_service_date
            and self.next_service_date < self.service_date
        ):
            raise ValueError(
                "Next service date cannot be before service date."
            )
        return self


class MaintenanceResponse(BaseModel):
    id: int
    maintenance_number: str
    car_id: int
    maintenance_type: str
    description: str | None = None
    service_provider: str | None = None
    service_date: date
    next_service_date: date | None = None
    odometer_reading: Decimal | None = None
    cost: Decimal
    status: str
    completed_at: datetime | None = None
    notes: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
