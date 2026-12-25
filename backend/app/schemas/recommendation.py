
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RecommendationCreate(BaseModel):
    preferences: dict[str, Any] = Field(default_factory=dict)


class RecommendationResponse(BaseModel):
    id: int
    customer_id: int | None = None
    preferences: dict[str, Any]
    recommended_car_ids: list[int]
    recommendation_type: str
    explanation: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
