
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CarCreate(BaseModel):
    branch_id: int
    brand: str = Field(min_length=2, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    variant: str | None = None
    manufacturing_year: int
    registration_number: str = Field(max_length=30)
    fuel_type: str
    transmission: str
    body_type: str | None = None
    seating_capacity: int = Field(gt=0)
    mileage: Decimal | None = None
    color: str | None = None
    price_per_day: Decimal = Field(ge=0)
    sale_price: Decimal | None = Field(default=None, ge=0)
    rental_enabled: bool = True
    sales_enabled: bool = False
    status: str = "available"
    description: str | None = None
    image_url: str | None = None
    insurance_expiry_date: date | None = None
    registration_expiry_date: date | None = None


class CarUpdate(BaseModel):
    branch_id: int | None = None
    brand: str | None = None
    model: str | None = None
    variant: str | None = None
    manufacturing_year: int | None = None
    registration_number: str | None = None
    fuel_type: str | None = None
    transmission: str | None = None
    body_type: str | None = None
    seating_capacity: int | None = None
    mileage: Decimal | None = None
    color: str | None = None
    price_per_day: Decimal | None = None
    sale_price: Decimal | None = None
    rental_enabled: bool | None = None
    sales_enabled: bool | None = None
    status: str | None = None
    description: str | None = None
    image_url: str | None = None
    insurance_expiry_date: date | None = None
    registration_expiry_date: date | None = None


class CarResponse(BaseModel):
    id: int
    branch_id: int
    brand: str
    model: str
    variant: str | None = None
    manufacturing_year: int
    registration_number: str
    fuel_type: str
    transmission: str
    body_type: str | None = None
    seating_capacity: int
    mileage: Decimal | None = None
    color: str | None = None
    price_per_day: Decimal
    sale_price: Decimal | None = None
    rental_enabled: bool
    sales_enabled: bool
    status: str
    description: str | None = None
    image_url: str | None = None
    insurance_expiry_date: date | None = None
    registration_expiry_date: date | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
