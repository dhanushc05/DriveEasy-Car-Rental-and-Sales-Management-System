
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CarComparisonItemCreate(BaseModel):
    comparison_id: int
    car_id: int


class CarComparisonItemResponse(BaseModel):
    id: int
    comparison_id: int
    car_id: int
    added_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
