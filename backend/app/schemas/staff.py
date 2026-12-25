
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class StaffCreate(BaseModel):
    user_id: int
    branch_id: int | None = None
    employee_id: str = Field(min_length=2, max_length=30)
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)


class StaffUpdate(BaseModel):
    branch_id: int | None = None
    designation: str | None = None
    phone: str | None = None


class StaffResponse(BaseModel):
    id: int
    user_id: int
    branch_id: int | None = None
    employee_id: str
    designation: str | None = None
    phone: str | None = None
    joining_date: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


from pydantic import EmailStr


class StaffAccountCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    branch_id: int | None = None
    employee_id: str = Field(min_length=2, max_length=30)
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)


class StaffAdminUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    branch_id: int | None = None
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)
    is_active: bool | None = None


class StaffSelfUpdate(BaseModel):
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)
