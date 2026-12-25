
import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User

from app.schemas.invoice import (
    InvoiceCreate,
    InvoiceUpdate,
    InvoiceResponse,
)

from app.services.invoice_service import InvoiceService


router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "message": "Invoice API is working",
    }


# Only admin and staff can create invoices.
@router.post(
    "/",
    response_model=InvoiceResponse,
    status_code=201,
)
def create_invoice(
    invoice_data: InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff")),
):
    return InvoiceService.create_invoice(
        db=db,
        invoice_data=invoice_data,
    )


# Admin/staff see all invoices.
# Customers see only their own invoices.
@router.get("/", response_model=list[InvoiceResponse])
def get_all_invoices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination values.",
        )

    return InvoiceService.get_all_invoices(
        db=db,
        skip=skip,
        limit=limit,
        current_user=current_user,
    )


@router.get(
    "/number/{invoice_number}",
    response_model=InvoiceResponse,
)
def get_invoice_by_number(
    invoice_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return InvoiceService.get_invoice_by_number(
        db=db,
        invoice_number=invoice_number,
        current_user=current_user,
    )


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice_by_id(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return InvoiceService.get_invoice_by_id(
        db=db,
        invoice_id=invoice_id,
        current_user=current_user,
    )


# Only admin and staff can update invoices.
@router.patch(
    "/{invoice_id}",
    response_model=InvoiceResponse,
)
def update_invoice(
    invoice_id: int,
    invoice_data: InvoiceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff")),
):
    return InvoiceService.update_invoice(
        db=db,
        invoice_id=invoice_id,
        invoice_data=invoice_data,
    )


# Only admin can delete invoices.
@router.delete("/{invoice_id}")
def delete_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    return InvoiceService.delete_invoice(
        db=db,
        invoice_id=invoice_id,
    )


# Customers can download only their own invoice PDFs.
@router.get("/{invoice_id}/pdf")
def download_invoice_pdf(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pdf_path = InvoiceService.generate_invoice_pdf(
        db=db,
        invoice_id=invoice_id,
        current_user=current_user,
    )

    if not os.path.isfile(pdf_path):
        raise HTTPException(
            status_code=404,
            detail="Invoice PDF not found.",
        )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=os.path.basename(pdf_path),
    )
