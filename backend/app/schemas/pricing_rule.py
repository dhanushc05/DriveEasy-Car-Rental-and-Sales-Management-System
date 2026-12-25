
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PricingRuleCreate(BaseModel):
    rule_name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    car_id: int | None = None
    branch_id: int | None = None
    pricing_type: str
    adjustment_value: Decimal
    start_date: date
    end_date: date
    priority: int = Field(default=1, ge=1)
    is_active: bool = True


class PricingRuleUpdate(BaseModel):
    rule_name: str | None = None
    description: str | None = None
    car_id: int | None = None
    branch_id: int | None = None
    pricing_type: str | None = None
    adjustment_value: Decimal | None = None
    start_date: date | None = None
    end_date: date | None = None
    priority: int | None = Field(default=None, ge=1)
    is_active: bool | None = None


class PricingRuleResponse(BaseModel):
    id: int
    rule_name: str
    description: str | None = None
    car_id: int | None = None
    branch_id: int | None = None
    pricing_type: str
    adjustment_value: Decimal
    start_date: date
    end_date: date
    priority: int
    is_active: bool
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
