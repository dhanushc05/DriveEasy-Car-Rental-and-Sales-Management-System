
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4
import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.booking import Booking
from app.models.sales_order import SalesOrder
from app.models.customer import Customer
from app.models.user import User

from app.schemas.payment import PaymentCreate

from app.integrations.razorpay import (
    create_razorpay_order,
    verify_razorpay_signature,
    fetch_razorpay_payment,
)

from app.config import settings


logger = logging.getLogger(__name__)


class PaymentService:

    @staticmethod
    def create_payment_order(
        db: Session,
        payment_data: PaymentCreate,
        current_user: User,
    ):
        # Only customers can initiate payments.
        if current_user.role != "customer":
            raise HTTPException(
                status_code=403,
                detail="Only customers can initiate payments.",
            )

        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer profile not found.",
            )

        # Determine payment source.
        if payment_data.booking_id is not None:

            booking = db.query(Booking).filter(
                Booking.id == payment_data.booking_id
            ).first()

            if not booking:
                raise HTTPException(
                    status_code=404,
                    detail="Booking not found.",
                )

            if booking.customer_id != customer.id:
                raise HTTPException(
                    status_code=403,
                    detail="This booking does not belong to you.",
                )

            if booking.status not in ["pending", "confirmed"]:
                raise HTTPException(
                    status_code=400,
                    detail="This booking cannot be paid.",
                )

            amount = Decimal(str(booking.total_amount))
            payment_type = "booking"
            booking_id = booking.id
            sales_order_id = None

        else:

            sales_order = db.query(SalesOrder).filter(
                SalesOrder.id == payment_data.sales_order_id
            ).first()

            if not sales_order:
                raise HTTPException(
                    status_code=404,
                    detail="Sales order not found.",
                )

            if sales_order.customer_id != customer.id:
                raise HTTPException(
                    status_code=403,
                    detail="This sales order does not belong to you.",
                )

            if sales_order.status not in ["pending", "confirmed"]:
                raise HTTPException(
                    status_code=400,
                    detail="This sales order cannot be paid.",
                )

            amount = Decimal(str(sales_order.total_amount))
            payment_type = "sales"
            booking_id = None
            sales_order_id = sales_order.id

        if amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid payment amount.",
            )

        # Prevent duplicate payments.
        existing_payment = db.query(Payment).filter(
            Payment.customer_id == customer.id,
            Payment.booking_id == booking_id,
            Payment.sales_order_id == sales_order_id,
            Payment.status.in_(["pending", "success"]),
        ).first()

        if existing_payment:
            raise HTTPException(
                status_code=409,
                detail="An active payment already exists for this order.",
            )

        payment_number = f"PAY-{uuid4().hex[:10].upper()}"

        # Create Razorpay order.
        try:
            razorpay_order = create_razorpay_order(
                amount=amount,
                receipt=payment_number,
            )

        except Exception as error:
            logger.exception("Razorpay order creation failed")

            raise HTTPException(
                status_code=502,
                detail="Unable to create Razorpay order. Check backend terminal logs.",
            ) from error

        # Save pending payment.
        payment = Payment(
            payment_number=payment_number,
            customer_id=customer.id,
            booking_id=booking_id,
            sales_order_id=sales_order_id,
            amount=amount,
            payment_type=payment_type,
            payment_method="razorpay",
            gateway_order_id=razorpay_order["id"],
            status="pending",
        )

        try:
            db.add(payment)
            db.commit()
            db.refresh(payment)

        except Exception as error:
            db.rollback()
            logger.exception("Unable to save payment information")

            raise HTTPException(
                status_code=500,
                detail="Unable to save payment information.",
            ) from error

        return {
            "payment": payment,
            "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            "razorpay_order_id": razorpay_order["id"],
            "amount": int(amount * 100),
            "currency": "INR",
        }

    @staticmethod
    def verify_payment(
        db: Session,
        payment_id: int,
        razorpay_order_id: str,
        razorpay_payment_id: str,
        razorpay_signature: str,
        current_user: User,
    ):

        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer profile not found.",
            )

        payment = db.query(Payment).filter(
            Payment.id == payment_id
        ).first()

        if not payment:
            raise HTTPException(
                status_code=404,
                detail="Payment not found.",
            )

        if payment.customer_id != customer.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot verify another customer's payment.",
            )

        if payment.status == "success":
            if payment.gateway_payment_id == razorpay_payment_id:
                return payment

            raise HTTPException(
                status_code=409,
                detail="Payment has already been completed.",
            )

        if payment.status != "pending":
            raise HTTPException(
                status_code=400,
                detail="This payment is not pending.",
            )

        if payment.gateway_order_id != razorpay_order_id:
            raise HTTPException(
                status_code=400,
                detail="Razorpay order ID does not match.",
            )

        # Verify Razorpay signature.
        try:
            is_valid = verify_razorpay_signature(
                order_id=razorpay_order_id,
                payment_id=razorpay_payment_id,
                signature=razorpay_signature,
            )

        except Exception as error:
            logger.exception("Signature verification failed")

            raise HTTPException(
                status_code=502,
                detail="Unable to verify Razorpay payment.",
            ) from error

        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail="Invalid Razorpay payment signature.",
            )

        # Fetch payment details from Razorpay.
        try:
            gateway_payment = fetch_razorpay_payment(
                razorpay_payment_id
            )

        except Exception as error:
            logger.exception("Unable to fetch Razorpay payment")

            raise HTTPException(
                status_code=502,
                detail="Unable to fetch payment details from Razorpay.",
            ) from error

        # Verify order association.
        if gateway_payment.get("order_id") != payment.gateway_order_id:
            raise HTTPException(
                status_code=400,
                detail="Payment does not belong to this Razorpay order.",
            )

        # Verify amount and currency.
        expected_amount = int(payment.amount * 100)

        if (
            gateway_payment.get("amount") != expected_amount
            or gateway_payment.get("currency") != "INR"
        ):
            raise HTTPException(
                status_code=400,
                detail="Payment amount or currency does not match.",
            )

        # Verify captured payment.
        if gateway_payment.get("status") != "captured":
            raise HTTPException(
                status_code=409,
                detail="Razorpay payment has not been captured yet.",
            )

        # Prevent duplicate transactions.
        duplicate_transaction = db.query(Payment).filter(
            Payment.transaction_id == razorpay_payment_id
        ).first()

        if duplicate_transaction:
            raise HTTPException(
                status_code=409,
                detail="This transaction has already been processed.",
            )

        payment.gateway_payment_id = razorpay_payment_id
        payment.transaction_id = razorpay_payment_id
        payment.status = "success"
        payment.paid_at = datetime.now(timezone.utc)

        try:
            db.commit()
            db.refresh(payment)

        except Exception as error:
            db.rollback()
            logger.exception("Unable to update payment status")

            raise HTTPException(
                status_code=500,
                detail="Unable to update payment status.",
            ) from error

        return payment
