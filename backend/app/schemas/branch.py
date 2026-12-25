
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BranchCreate(BaseModel):
    branch_name: str = Field(min_length=2, max_length=150)
    branch_code: str = Field(min_length=2, max_length=30)
    address: str
    city: str
    state: str
    postal_code: str = Field(max_length=10)
    phone: str | None = None
    email: EmailStr | None = None
    is_active: bool = True


class BranchUpdate(BaseModel):
    branch_name: str | None = None
    branch_code: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None


class BranchResponse(BaseModel):
    id: int
    branch_name: str
    branch_code: str
    address: str
    city: str
    state: str
    postal_code: str
    phone: str | None = None
    email: str | None = None
    is_active: bool
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
