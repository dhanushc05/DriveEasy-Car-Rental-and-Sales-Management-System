from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    field_validator
)


class ReviewCreate(BaseModel):
    car_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None

    rating: int = Field(ge=1, le=5)
    title: str | None = Field(default=None, max_length=150)
    comment: str | None = None

    @model_validator(mode="after")
    def validate_order_reference(self):
        if (self.booking_id is None) == (self.sales_order_id is None):
            raise ValueError(
                "Provide exactly one of booking_id or sales_order_id"
            )
        return self


class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    title: str | None = Field(default=None, max_length=150)
    comment: str | None = None


class ReviewModeration(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        if value not in ["pending", "approved", "rejected"]:
            raise ValueError(
                "Status must be pending, approved or rejected"
            )
        return value


class ReviewResponse(BaseModel):
    id: int
    customer_id: int
    car_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None

    rating: int
    title: str | None = None
    comment: str | None = None
    status: str

    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)