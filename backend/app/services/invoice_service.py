
import logging
from pathlib import Path
from uuid import uuid4
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from app.models.invoice import Invoice
from app.models.customer import Customer
from app.models.booking import Booking
from app.models.sales_order import SalesOrder
from app.models.payment import Payment
from app.models.user import User


logger = logging.getLogger(__name__)


class InvoiceService:

    @staticmethod
    def _check_invoice_access(
        db: Session,
        invoice: Invoice,
        current_user: User | None,
    ):
        if current_user is None:
            return

        # Admin and staff can view all invoices.
        if current_user.role in ["admin", "staff"]:
            return

        # Customers can view only their own invoices.
        if current_user.role != "customer":
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this invoice.",
            )

        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer profile not found.",
            )

        if invoice.customer_id != customer.id:
            raise HTTPException(
                status_code=404,
                detail="Invoice not found.",
            )

    @staticmethod
    def create_invoice(db: Session, invoice_data):

        data = invoice_data.model_dump()

        existing_invoice = db.query(Invoice).filter(
            Invoice.invoice_number == data["invoice_number"]
        ).first()

        if existing_invoice:
            raise HTTPException(
                status_code=409,
                detail="Invoice number already exists",
            )

        customer = db.query(Customer).filter(
            Customer.id == data["customer_id"]
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found",
            )

        booking_id = data.get("booking_id")
        sales_order_id = data.get("sales_order_id")

        if bool(booking_id) == bool(sales_order_id):
            raise HTTPException(
                status_code=400,
                detail="Provide either booking_id or sales_order_id",
            )

        if booking_id:
            booking = db.query(Booking).filter(
                Booking.id == booking_id
            ).first()

            if not booking or booking.customer_id != data["customer_id"]:
                raise HTTPException(
                    status_code=404,
                    detail="Booking not found for this customer",
                )

        if sales_order_id:
            sales_order = db.query(SalesOrder).filter(
                SalesOrder.id == sales_order_id
            ).first()

            if (
                not sales_order
                or sales_order.customer_id != data["customer_id"]
            ):
                raise HTTPException(
                    status_code=404,
                    detail="Sales order not found for this customer",
                )

        payment_id = data.get("payment_id")

        if payment_id:
            payment = db.query(Payment).filter(
                Payment.id == payment_id
            ).first()

            if (
                not payment
                or payment.customer_id != data["customer_id"]
            ):
                raise HTTPException(
                    status_code=404,
                    detail="Payment not found for this customer",
                )

            if payment.status != "success":
                raise HTTPException(
                    status_code=400,
                    detail="Only successful payments can be linked",
                )

        subtotal = Decimal(str(data["subtotal"]))
        discount = Decimal(str(data["discount_amount"]))
        tax = Decimal(str(data["tax_amount"]))

        if subtotal < 0 or discount < 0 or tax < 0:
            raise HTTPException(
                status_code=400,
                detail="Invoice amounts cannot be negative",
            )

        if discount > subtotal:
            raise HTTPException(
                status_code=400,
                detail="Discount cannot exceed subtotal",
            )

        data["total_amount"] = subtotal - discount + tax

        invoice = Invoice(**data)

        try:
            db.add(invoice)
            db.commit()
            db.refresh(invoice)
            return invoice

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Invoice could not be created due to a database constraint",
            )

        except Exception:
            db.rollback()
            logger.exception("Invoice creation failed")
            raise HTTPException(
                status_code=500,
                detail="Unable to create invoice",
            )

    @staticmethod
    def get_all_invoices(
        db: Session,
        skip=0,
        limit=100,
        current_user: User | None = None,
    ):

        query = db.query(Invoice)

        if current_user is not None:

            if current_user.role in ["admin", "staff"]:
                pass

            elif current_user.role == "customer":

                customer = db.query(Customer).filter(
                    Customer.user_id == current_user.id
                ).first()

                if not customer:
                    raise HTTPException(
                        status_code=404,
                        detail="Customer profile not found.",
                    )

                query = query.filter(
                    Invoice.customer_id == customer.id
                )

            else:
                raise HTTPException(
                    status_code=403,
                    detail="You do not have permission to view invoices.",
                )

        return (
            query
            .order_by(Invoice.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_invoice_by_id(
        db: Session,
        invoice_id: int,
        current_user: User | None = None,
    ):

        invoice = db.query(Invoice).filter(
            Invoice.id == invoice_id
        ).first()

        if not invoice:
            raise HTTPException(
                status_code=404,
                detail="Invoice not found",
            )

        InvoiceService._check_invoice_access(
            db,
            invoice,
            current_user,
        )

        return invoice

    @staticmethod
    def get_invoice_by_number(
        db: Session,
        invoice_number: str,
        current_user: User | None = None,
    ):

        invoice = db.query(Invoice).filter(
            Invoice.invoice_number == invoice_number
        ).first()

        if not invoice:
            raise HTTPException(
                status_code=404,
                detail="Invoice not found",
            )

        InvoiceService._check_invoice_access(
            db,
            invoice,
            current_user,
        )

        return invoice

    @staticmethod
    def update_invoice(
        db: Session,
        invoice_id: int,
        invoice_data,
    ):

        invoice = InvoiceService.get_invoice_by_id(
            db,
            invoice_id,
        )

        data = invoice_data.model_dump(exclude_unset=True)

        allowed_fields = {
            "payment_id",
            "discount_amount",
            "tax_amount",
            "due_date",
            "status",
            "pdf_path",
        }

        # Validate linked payment ownership and status.
        if "payment_id" in data and data["payment_id"] is not None:

            payment = db.query(Payment).filter(
                Payment.id == data["payment_id"]
            ).first()

            if (
                not payment
                or payment.customer_id != invoice.customer_id
            ):
                raise HTTPException(
                    status_code=404,
                    detail="Payment not found for this invoice customer",
                )

            if payment.status != "success":
                raise HTTPException(
                    status_code=400,
                    detail="Only successful payments can be linked",
                )

        for field, value in data.items():
            if field in allowed_fields:
                setattr(invoice, field, value)

        subtotal = Decimal(str(invoice.subtotal))
        discount = Decimal(str(invoice.discount_amount))
        tax = Decimal(str(invoice.tax_amount))

        if subtotal < 0 or discount < 0 or tax < 0:
            raise HTTPException(
                status_code=400,
                detail="Invoice amounts cannot be negative",
            )

        if discount > subtotal:
            raise HTTPException(
                status_code=400,
                detail="Discount cannot exceed subtotal",
            )

        invoice.total_amount = subtotal - discount + tax

        try:
            db.commit()
            db.refresh(invoice)
            return invoice

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Invoice update failed",
            )

        except Exception:
            db.rollback()
            logger.exception("Invoice update failed")
            raise HTTPException(
                status_code=500,
                detail="Unable to update invoice",
            )

    @staticmethod
    def delete_invoice(db: Session, invoice_id: int):

        invoice = InvoiceService.get_invoice_by_id(
            db,
            invoice_id,
        )

        pdf_path = invoice.pdf_path

        db.delete(invoice)

        try:
            db.commit()

        except Exception:
            db.rollback()
            logger.exception("Invoice deletion failed")
            raise HTTPException(
                status_code=500,
                detail="Unable to delete invoice",
            )

        # Delete only files inside the invoice upload directory.
        if pdf_path:
            invoice_dir = (
                Path(__file__).resolve().parents[2]
                / "uploads"
                / "invoices"
            ).resolve()

            file_path = Path(pdf_path).resolve()

            if file_path.is_relative_to(invoice_dir) and file_path.is_file():
                file_path.unlink(missing_ok=True)

        return {
            "status": "success",
            "message": "Invoice deleted successfully",
        }

    @staticmethod
    def generate_invoice_pdf(
        db: Session,
        invoice_id: int,
        current_user: User | None = None,
    ):

        invoice = InvoiceService.get_invoice_by_id(
            db,
            invoice_id,
            current_user,
        )

        customer = db.query(Customer).filter(
            Customer.id == invoice.customer_id
        ).first()

        project_dir = Path(__file__).resolve().parents[2]
        invoice_dir = project_dir / "uploads" / "invoices"
        invoice_dir.mkdir(parents=True, exist_ok=True)

        filename = (
            f"{invoice.invoice_number}_{uuid4().hex[:8]}.pdf"
        )

        file_path = invoice_dir / filename

        document = SimpleDocTemplate(
            str(file_path),
            pagesize=A4,
        )

        styles = getSampleStyleSheet()
        content = []

        content.append(
            Paragraph("DriveEasy", styles["Title"])
        )

        content.append(
            Paragraph("Invoice", styles["Heading1"])
        )

        content.append(Spacer(1, 20))

        customer_name = (
            getattr(customer, "full_name", None)
            or f"Customer #{invoice.customer_id}"
        )

        details = [
            ["Invoice Number", invoice.invoice_number],
            ["Customer", customer_name],
            ["Invoice Date", str(invoice.invoice_date)],
            ["Due Date", str(invoice.due_date or "N/A")],
            ["Booking ID", str(invoice.booking_id or "N/A")],
            ["Sales Order ID", str(invoice.sales_order_id or "N/A")],
            ["Status", invoice.status],
        ]

        table = Table(details, colWidths=[150, 300])

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))

        content.append(table)
        content.append(Spacer(1, 25))

        amount_details = [
            ["Description", "Amount"],
            ["Subtotal", str(invoice.subtotal)],
            ["Discount", str(invoice.discount_amount)],
            ["Tax", str(invoice.tax_amount)],
            ["Total Amount", str(invoice.total_amount)],
        ]

        amount_table = Table(
            amount_details,
            colWidths=[225, 225],
        )

        amount_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))

        content.append(amount_table)

        try:
            document.build(content)

            invoice.pdf_path = str(file_path)

            db.commit()
            db.refresh(invoice)

        except Exception:
            db.rollback()
            file_path.unlink(missing_ok=True)

            logger.exception("Invoice PDF generation failed")

            raise HTTPException(
                status_code=500,
                detail="Unable to generate invoice PDF",
            )

        return str(file_path)
    