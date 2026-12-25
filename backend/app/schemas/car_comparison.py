
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CarComparisonCreate(BaseModel):
    title: str | None = Field(default=None, max_length=150)


class CarComparisonUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=150)


class CarComparisonResponse(BaseModel):
    id: int
    customer_id: int
    title: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
