
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.customer import Customer
from app.schemas.coupon import (
    CouponCreate,
    CouponUpdate,
    CouponResponse
)
from app.services.coupon_service import CouponService


router = APIRouter()


# Request schemas
class CouponValidateRequest(BaseModel):
    code: str
    order_amount: Decimal = Field(gt=0)


class CouponRedeemRequest(BaseModel):
    code: str
    booking_id: int | None = None
    sales_order_id: int | None = None


# Helper: Admin permission
def check_admin(current_user: User):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can manage coupons"
        )


# Helper: Get customer profile
def get_customer_id(db: Session, current_user: User):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return customer.id


# Health check
@router.get("/health")
def route_health():
    return {"status": "success"}


# Create coupon
@router.post(
    "/",
    response_model=CouponResponse,
    status_code=status.HTTP_201_CREATED
)
def create_coupon(
    data: CouponCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    try:
        return CouponService.create_coupon(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Get all coupons
@router.get("/", response_model=list[CouponResponse])
def get_all_coupons(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return CouponService.get_all_coupons(db)


# Validate coupon
@router.post("/validate")
def validate_coupon(
    data: CouponValidateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        return CouponService.validate_coupon(
            db=db,
            code=data.code,
            customer_id=customer_id,
            order_amount=data.order_amount
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Redeem coupon
@router.post("/redeem")
def redeem_coupon(
    data: CouponRedeemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        redemption = CouponService.redeem_coupon(
            db=db,
            code=data.code,
            customer_id=customer_id,
            booking_id=data.booking_id,
            sales_order_id=data.sales_order_id
        )

        return {
            "message": "Coupon redeemed successfully",
            "redemption_id": redemption.id,
            "coupon_id": redemption.coupon_id,
            "customer_id": redemption.customer_id,
            "booking_id": redemption.booking_id,
            "sales_order_id": redemption.sales_order_id,
            "discount_amount": redemption.discount_amount,
            "redeemed_at": redemption.redeemed_at
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Get coupon by ID
@router.get("/{coupon_id}", response_model=CouponResponse)
def get_coupon_by_id(
    coupon_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    coupon = CouponService.get_coupon_by_id(db, coupon_id)

    if not coupon:
        raise HTTPException(
            status_code=404,
            detail="Coupon not found"
        )

    return coupon


# Update coupon
@router.patch("/{coupon_id}", response_model=CouponResponse)
def update_coupon(
    coupon_id: int,
    data: CouponUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    try:
        return CouponService.update_coupon(
            db,
            coupon_id,
            data
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Delete coupon
@router.delete("/{coupon_id}")
def delete_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    try:
        CouponService.delete_coupon(db, coupon_id)

        return {
            "message": "Coupon deleted successfully"
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
