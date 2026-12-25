from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class InvoiceCreate(BaseModel):

    invoice_number: str = Field(max_length=30)

    customer_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None
    payment_id: int | None = None

    subtotal: Decimal = Field(ge=0)
    discount_amount: Decimal = Field(default=0, ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)

    total_amount: Decimal = Field(ge=0)

    invoice_date: date
    due_date: date | None = None

    status: str = "unpaid"
    notes: str | None = None


class InvoiceUpdate(BaseModel):

    payment_id: int | None = None
    discount_amount: Decimal | None = Field(default=None, ge=0)
    tax_amount: Decimal | None = Field(default=None, ge=0)
    due_date: date | None = None
    status: str | None = None


class InvoiceResponse(BaseModel):

    id: int
    invoice_number: str

    customer_id: int
    booking_id: int | None = None
    sales_order_id: int | None = None
    payment_id: int | None = None

    subtotal: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal

    invoice_date: date
    due_date: date | None = None

    status: str
    pdf_path: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)