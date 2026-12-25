
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

files = {
    "app/schemas/rental.py": '''
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class RentalStart(BaseModel):
    booking_id: int = Field(gt=0)
    starting_odometer: Decimal | None = Field(default=None, ge=0)
    fuel_level_at_pickup: str | None = None


class RentalReturn(BaseModel):
    ending_odometer: Decimal = Field(ge=0)
    fuel_level_at_return: str | None = None
    additional_charges: Decimal = Field(default=0, ge=0)
    return_notes: str | None = None


class RentalResponse(BaseModel):
    id: int
    rental_number: str
    booking_id: int
    actual_pickup_date: datetime | None = None
    expected_return_date: date
    actual_return_date: datetime | None = None
    starting_odometer: Decimal | None = None
    ending_odometer: Decimal | None = None
    fuel_level_at_pickup: str | None = None
    fuel_level_at_return: str | None = None
    additional_charges: Decimal
    late_return_charges: Decimal
    status: str
    return_notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
''',

    "app/repositories/rental_repository.py": '''
from sqlalchemy.orm import Session
from app.models.rental import Rental


class RentalRepository:

    @staticmethod
    def get_by_id(db: Session, rental_id: int):
        return db.query(Rental).filter(
            Rental.id == rental_id
        ).first()

    @staticmethod
    def get_by_number(db: Session, rental_number: str):
        return db.query(Rental).filter(
            Rental.rental_number == rental_number
        ).first()

    @staticmethod
    def get_by_booking(db: Session, booking_id: int):
        return db.query(Rental).filter(
            Rental.booking_id == booking_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Rental).order_by(
            Rental.created_at.desc()
        ).offset(skip).limit(limit).all()
''',

    "app/services/rental_service.py": '''
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.rental import Rental
from app.models.booking import Booking
from app.models.car import Car
from app.models.staff import Staff


class RentalService:

    @staticmethod
    def get_staff_branch(db: Session, user):
        staff = db.query(Staff).filter(
            Staff.user_id == user.id
        ).first()

        if staff is None or staff.branch_id is None:
            raise ValueError("Staff branch assignment is required")

        return staff.branch_id

    @staticmethod
    def start_rental(db: Session, user, data):

        booking = db.query(Booking).filter(
            Booking.id == data.booking_id
        ).with_for_update().first()

        if booking is None:
            raise ValueError("Booking not found")

        if user.role == "staff":
            branch_id = RentalService.get_staff_branch(db, user)
            if booking.pickup_branch_id != branch_id:
                raise ValueError("You cannot manage bookings from another branch")

        if booking.status != "confirmed":
            raise ValueError("Only confirmed bookings can start a rental")

        if booking.start_date > datetime.now().date():
            raise ValueError("Rental cannot start before the booking pickup date")

        existing = db.query(Rental).filter(
            Rental.booking_id == booking.id
        ).first()

        if existing:
            raise ValueError("A rental already exists for this booking")

        car = db.query(Car).filter(
            Car.id == booking.car_id
        ).with_for_update().first()

        if car is None:
            raise ValueError("Booked car not found")

        if car.status != "available":
            raise ValueError("Car is not currently available for handover")

        if (
            data.starting_odometer is not None
            and data.starting_odometer < 0
        ):
            raise ValueError("Starting odometer cannot be negative")

        rental = Rental(
            rental_number=f"RN-{uuid4().hex[:12].upper()}",
            booking_id=booking.id,
            actual_pickup_date=datetime.now(timezone.utc),
            expected_return_date=booking.end_date,
            starting_odometer=data.starting_odometer,
            fuel_level_at_pickup=data.fuel_level_at_pickup,
            additional_charges=Decimal("0.00"),
            late_return_charges=Decimal("0.00"),
            status="active"
        )

        try:
            db.add(rental)
            car.status = "rented"
            db.commit()
            db.refresh(rental)
            return rental
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def return_rental(db: Session, user, rental_id: int, data):

        rental = db.query(Rental).filter(
            Rental.id == rental_id
        ).with_for_update().first()

        if rental is None:
            raise ValueError("Rental not found")

        if rental.status != "active":
            raise ValueError("Only active rentals can be returned")

        booking = db.query(Booking).filter(
            Booking.id == rental.booking_id
        ).first()

        if booking is None:
            raise ValueError("Associated booking not found")

        if user.role == "staff":
            branch_id = RentalService.get_staff_branch(db, user)
            if booking.pickup_branch_id != branch_id:
                raise ValueError("You cannot manage rentals from another branch")

        if (
            rental.starting_odometer is not None
            and data.ending_odometer < rental.starting_odometer
        ):
            raise ValueError(
                "Ending odometer cannot be less than starting odometer"
            )

        returned_at = datetime.now(timezone.utc)
        overdue_days = max(
            0,
            (returned_at.date() - rental.expected_return_date).days
        )

        daily_rate = Decimal(str(booking.daily_rate))
        late_fee = daily_rate * overdue_days

        car = db.query(Car).filter(
            Car.id == booking.car_id
        ).with_for_update().first()

        try:
            rental.actual_return_date = returned_at
            rental.ending_odometer = data.ending_odometer
            rental.fuel_level_at_return = data.fuel_level_at_return
            rental.additional_charges = data.additional_charges
            rental.late_return_charges = late_fee
            rental.return_notes = data.return_notes
            rental.status = "completed"

            if car is not None:
                car.status = "available"

            booking.status = "completed"

            db.commit()
            db.refresh(rental)
            return rental
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(db: Session, rental_id: int):
        return db.query(Rental).filter(
            Rental.id == rental_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Rental).order_by(
            Rental.created_at.desc()
        ).offset(skip).limit(limit).all()

    @staticmethod
    def get_customer_rentals(db: Session, customer_id: int):
        return db.query(Rental).join(
            Booking, Rental.booking_id == Booking.id
        ).filter(
            Booking.customer_id == customer_id
        ).order_by(Rental.created_at.desc()).all()

    @staticmethod
    def get_branch_rentals(db: Session, branch_id: int, skip=0, limit=100):
        return db.query(Rental).join(
            Booking, Rental.booking_id == Booking.id
        ).filter(
            Booking.pickup_branch_id == branch_id
        ).order_by(Rental.created_at.desc()).offset(skip).limit(limit).all()
''',

    "app/routes/rentals.py": '''
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_roles
from app.models.customer import Customer
from app.models.booking import Booking
from app.models.staff import Staff
from app.schemas.rental import RentalStart, RentalReturn, RentalResponse
from app.services.rental_service import RentalService

router = APIRouter()


@router.get("/health")
def route_health():
    return {"status": "success", "module": "Rental Management"}


@router.post(
    "/",
    response_model=RentalResponse,
    status_code=status.HTTP_201_CREATED
)
def start_rental(
    data: RentalStart,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    try:
        return RentalService.start_rental(db, current_user, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me", response_model=list[RentalResponse])
def my_rentals(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return RentalService.get_customer_rentals(db, customer.id)


@router.get("/", response_model=list[RentalResponse])
def list_rentals(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    if current_user.role == "admin":
        return RentalService.get_all(db, skip, limit)

    try:
        branch_id = RentalService.get_staff_branch(db, current_user)
        return RentalService.get_branch_rentals(
            db, branch_id, skip, limit
        )
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc))


@router.get("/{rental_id}", response_model=RentalResponse)
def get_rental(
    rental_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff", "customer"))
):
    rental = RentalService.get_by_id(db, rental_id)

    if rental is None:
        raise HTTPException(status_code=404, detail="Rental not found")

    booking = db.query(Booking).filter(
        Booking.id == rental.booking_id
    ).first()

    if current_user.role == "customer":
        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if customer is None or booking.customer_id != customer.id:
            raise HTTPException(status_code=403, detail="Access denied")

    elif current_user.role == "staff":
        try:
            branch_id = RentalService.get_staff_branch(db, current_user)
        except ValueError as exc:
            raise HTTPException(status_code=403, detail=str(exc))

        if booking.pickup_branch_id != branch_id:
            raise HTTPException(status_code=403, detail="Access denied")

    return rental


@router.patch("/{rental_id}/return", response_model=RentalResponse)
def return_rental(
    rental_id: int,
    data: RentalReturn,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    try:
        return RentalService.return_rental(
            db, current_user, rental_id, data
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
'''
}

for relative_path, content in files.items():
    path = BASE_DIR / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Updated: {relative_path}")

print("\nRental Management files created successfully!")
