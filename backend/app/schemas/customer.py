
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    user_id: int
    phone: str | None = Field(default=None, max_length=15)
    driving_license_number: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, max_length=10)


class CustomerUpdate(BaseModel):
    phone: str | None = None
    driving_license_number: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None


class CustomerResponse(BaseModel):
    id: int
    user_id: int
    phone: str | None = None
    driving_license_number: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class CustomerProfileCreate(BaseModel):
    phone: str | None = Field(default=None, max_length=15)
    driving_license_number: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, max_length=10)
