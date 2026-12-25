
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CarImageCreate(BaseModel):
    car_id: int
    image_url: str
    is_primary: bool = False
    display_order: int = 0


class CarImageUpdate(BaseModel):
    is_primary: bool | None = None
    display_order: int | None = None


class CarImageResponse(BaseModel):
    id: int
    car_id: int
    image_url: str
    is_primary: bool
    display_order: int
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
