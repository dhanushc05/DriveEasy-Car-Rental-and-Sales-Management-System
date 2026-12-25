from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CouponCreate(BaseModel):
    code: str = Field(min_length=3, max_length=50)
    description: str | None = None

    discount_type: str
    discount_value: Decimal = Field(gt=0)

    minimum_order_amount: Decimal = Field(default=0, ge=0)
    maximum_discount_amount: Decimal | None = Field(default=None, gt=0)

    start_date: date
    expiry_date: date

    usage_limit: int | None = Field(default=None, gt=0)
    usage_limit_per_customer: int = Field(default=1, gt=0)

    is_active: bool = True

    @field_validator("discount_type")
    @classmethod
    def validate_discount_type(cls, value):
        value = value.lower()

        if value not in ["percentage", "fixed"]:
            raise ValueError(
                "discount_type must be percentage or fixed"
            )

        return value

    @field_validator("expiry_date")
    @classmethod
    def validate_expiry_date(cls, value, info):
        start_date = info.data.get("start_date")

        if start_date and value < start_date:
            raise ValueError(
                "Expiry date cannot be before start date"
            )

        return value

    @field_validator("discount_value")
    @classmethod
    def validate_discount_value(cls, value, info):
        discount_type = info.data.get("discount_type")

        if discount_type == "percentage" and value > 100:
            raise ValueError(
                "Percentage discount cannot exceed 100"
            )

        return value


class CouponUpdate(BaseModel):
    description: str | None = None
    discount_type: str | None = None

    discount_value: Decimal | None = Field(default=None, gt=0)
    minimum_order_amount: Decimal | None = Field(default=None, ge=0)
    maximum_discount_amount: Decimal | None = Field(default=None, gt=0)

    start_date: date | None = None
    expiry_date: date | None = None

    usage_limit: int | None = Field(default=None, gt=0)
    usage_limit_per_customer: int | None = Field(default=None, gt=0)

    is_active: bool | None = None


class CouponResponse(BaseModel):
    id: int
    code: str
    description: str | None = None

    discount_type: str
    discount_value: Decimal

    minimum_order_amount: Decimal
    maximum_discount_amount: Decimal | None = None

    start_date: date
    expiry_date: date

    usage_limit: int | None = None
    usage_limit_per_customer: int

    used_count: int
    is_active: bool

    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)