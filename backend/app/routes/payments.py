
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.payment import (
    PaymentCreate,
    PaymentVerify,
    PaymentResponse,
    PaymentOrderResponse,
)
from app.services.payment_service import PaymentService


router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "message": "Payment API is working",
    }


@router.post(
    "/order",
    response_model=PaymentOrderResponse,
    status_code=201,
)
def create_payment_order(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return PaymentService.create_payment_order(
        db=db,
        payment_data=payment_data,
        current_user=current_user,
    )


@router.post(
    "/verify",
    response_model=PaymentResponse,
)
def verify_payment(
    payment_data: PaymentVerify,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return PaymentService.verify_payment(
        db=db,
        payment_id=payment_data.payment_id,
        razorpay_order_id=payment_data.razorpay_order_id,
        razorpay_payment_id=payment_data.razorpay_payment_id,
        razorpay_signature=payment_data.razorpay_signature,
        current_user=current_user,
    )
