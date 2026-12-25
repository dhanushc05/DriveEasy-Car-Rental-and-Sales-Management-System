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
