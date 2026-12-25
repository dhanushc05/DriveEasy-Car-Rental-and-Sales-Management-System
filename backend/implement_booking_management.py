
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

files = {
    "app/schemas/booking.py": '''
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class BookingCreate(BaseModel):
    car_id: int = Field(gt=0)
    pickup_branch_id: int = Field(gt=0)
    start_date: date
    end_date: date
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("End date must be after start date")
        return self


class BookingStatusUpdate(BaseModel):
    status: str


class BookingResponse(BaseModel):
    id: int
    booking_number: str
    customer_id: int
    car_id: int
    pickup_branch_id: int
    start_date: date
    end_date: date
    daily_rate: Decimal
    total_amount: Decimal
    status: str
    notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
''',

    "app/repositories/booking_repository.py": '''
from sqlalchemy.orm import Session
from app.models.booking import Booking


class BookingRepository:

    @staticmethod
    def get_by_id(db: Session, booking_id: int):
        return db.query(Booking).filter(
            Booking.id == booking_id
        ).first()

    @staticmethod
    def get_by_number(db: Session, booking_number: str):
        return db.query(Booking).filter(
            Booking.booking_number == booking_number
        ).first()

    @staticmethod
    def get_by_customer(db: Session, customer_id: int):
        return db.query(Booking).filter(
            Booking.customer_id == customer_id
        ).order_by(Booking.created_at.desc()).all()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Booking).order_by(
            Booking.created_at.desc()
        ).offset(skip).limit(limit).all()
''',

    "app/services/booking_service.py": '''
from datetime import date
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.car import Car
from app.models.branch import Branch
from app.models.customer import Customer
from app.models.staff import Staff


class BookingService:

    ACTIVE_STATUSES = ["pending", "confirmed"]

    @staticmethod
    def check_availability(
        db: Session,
        car_id: int,
        start_date: date,
        end_date: date
    ):
        if end_date <= start_date:
            raise ValueError("End date must be after start date")

        overlapping = db.query(Booking).filter(
            Booking.car_id == car_id,
            Booking.status.in_(BookingService.ACTIVE_STATUSES),
            Booking.start_date < end_date,
            Booking.end_date > start_date
        ).first()

        return overlapping is None

    @staticmethod
    def create(db: Session, user, data):

        customer = db.query(Customer).filter(
            Customer.user_id == user.id
        ).first()

        if customer is None:
            raise ValueError(
                "Customer profile not found. Create your profile first."
            )

        # Lock the car row to reduce simultaneous booking conflicts.
        car = db.query(Car).filter(
            Car.id == data.car_id
        ).with_for_update().first()

        if car is None:
            raise ValueError("Car not found")

        if car.status != "available" or not car.rental_enabled:
            raise ValueError("This car is not available for rental")

        branch = db.query(Branch).filter(
            Branch.id == data.pickup_branch_id,
            Branch.is_active == True
        ).first()

        if branch is None:
            raise ValueError("Active pickup branch not found")

        if data.end_date <= data.start_date:
            raise ValueError("End date must be after start date")

        if not BookingService.check_availability(
            db, car.id, data.start_date, data.end_date
        ):
            raise ValueError(
                "Car is already booked for the selected dates"
            )

        rental_days = (data.end_date - data.start_date).days
        daily_rate = Decimal(str(car.price_per_day))
        total_amount = daily_rate * rental_days

        booking = Booking(
            booking_number=f"BK-{uuid4().hex[:12].upper()}",
            customer_id=customer.id,
            car_id=car.id,
            pickup_branch_id=branch.id,
            start_date=data.start_date,
            end_date=data.end_date,
            daily_rate=daily_rate,
            total_amount=total_amount,
            status="pending",
            notes=data.notes
        )

        try:
            db.add(booking)
            db.commit()
            db.refresh(booking)
            return booking
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(db: Session, booking_id: int):
        return db.query(Booking).filter(
            Booking.id == booking_id
        ).first()

    @staticmethod
    def get_customer_bookings(db: Session, customer_id: int):
        return db.query(Booking).filter(
            Booking.customer_id == customer_id
        ).order_by(Booking.created_at.desc()).all()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Booking).order_by(
            Booking.created_at.desc()
        ).offset(skip).limit(limit).all()

    @staticmethod
    def get_branch_bookings(db: Session, branch_id: int, skip=0, limit=100):
        return db.query(Booking).filter(
            Booking.pickup_branch_id == branch_id
        ).order_by(Booking.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_status(db: Session, booking: Booking, new_status: str):
        allowed = {
            "pending": ["confirmed", "cancelled"],
            "confirmed": ["cancelled"]
        }

        if new_status not in allowed.get(booking.status, []):
            raise ValueError(
                f"Cannot change booking from {booking.status} to {new_status}"
            )

        booking.status = new_status
        db.commit()
        db.refresh(booking)
        return booking

    @staticmethod
    def cancel_by_customer(db: Session, booking: Booking):
        if booking.status not in ["pending", "confirmed"]:
            raise ValueError("This booking cannot be cancelled")

        booking.status = "cancelled"
        db.commit()
        db.refresh(booking)
        return booking
''',

    "app/routes/bookings.py": '''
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
'''
}

for relative_path, content in files.items():
    path = BASE_DIR / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Updated: {relative_path}")

print("\nBooking Management files created successfully!")
