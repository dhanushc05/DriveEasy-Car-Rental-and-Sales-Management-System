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
