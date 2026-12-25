from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.customer import Customer
from app.models.staff import Staff
from app.models.booking import Booking
from app.schemas.booking import (
    BookingCreate,
    BookingResponse,
    BookingStatusUpdate
)
from app.services.booking_service import BookingService

router = APIRouter()


@router.get("/health")
def route_health():
    return {"status": "success", "module": "Booking Management"}


@router.get("/availability")
def check_car_availability(
    car_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        available = BookingService.check_availability(
            db, car_id, start_date, end_date
        )
        return {
            "car_id": car_id,
            "start_date": start_date,
            "end_date": end_date,
            "available": available
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    try:
        return BookingService.create(db, current_user, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me", response_model=list[BookingResponse])
def my_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return BookingService.get_customer_bookings(db, customer.id)


@router.get("/", response_model=list[BookingResponse])
def list_bookings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff", "customer"))
):
    if current_user.role == "admin":
        return BookingService.get_all(db, skip, limit)

    if current_user.role == "staff":
        staff = db.query(Staff).filter(
            Staff.user_id == current_user.id
        ).first()

        if staff is None or staff.branch_id is None:
            raise HTTPException(
                status_code=403,
                detail="Staff branch assignment is required"
            )

        return BookingService.get_branch_bookings(
            db, staff.branch_id, skip, limit
        )

    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return BookingService.get_customer_bookings(db, customer.id)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff", "customer"))
):
    booking = BookingService.get_by_id(db, booking_id)

    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.role == "customer":
        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if customer is None or booking.customer_id != customer.id:
            raise HTTPException(status_code=403, detail="Access denied")

    elif current_user.role == "staff":
        staff = db.query(Staff).filter(
            Staff.user_id == current_user.id
        ).first()

        if staff is None or staff.branch_id != booking.pickup_branch_id:
            raise HTTPException(status_code=403, detail="Access denied")

    return booking


@router.patch("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: int,
    data: BookingStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    booking = BookingService.get_by_id(db, booking_id)

    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.role == "staff":
        staff = db.query(Staff).filter(
            Staff.user_id == current_user.id
        ).first()

        if staff is None or staff.branch_id != booking.pickup_branch_id:
            raise HTTPException(status_code=403, detail="Access denied")

    try:
        return BookingService.update_status(db, booking, data.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    booking = BookingService.get_by_id(db, booking_id)

    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")

    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None or booking.customer_id != customer.id:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        return BookingService.cancel_by_customer(db, booking)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
