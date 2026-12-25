
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class DamageCreate(BaseModel):
    inspection_id: int
    damage_type: str
    damage_location: str
    description: str | None = None
    severity: str
    repair_cost: Decimal = Field(default=0, ge=0)
    status: str = "reported"


class DamageUpdate(BaseModel):
    damage_type: str | None = None
    damage_location: str | None = None
    description: str | None = None
    severity: str | None = None
    repair_cost: Decimal | None = Field(default=None, ge=0)
    status: str | None = None
    resolved_at: datetime | None = None


class DamageResponse(BaseModel):
    id: int
    inspection_id: int
    damage_type: str
    damage_location: str
    description: str | None = None
    severity: str
    repair_cost: Decimal
    status: str
    reported_at: datetime | None = None
    resolved_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
