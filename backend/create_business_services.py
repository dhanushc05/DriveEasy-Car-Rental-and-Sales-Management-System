
from pathlib import Path

SERVICE_DIR = Path("app/services")
SERVICE_DIR.mkdir(parents=True, exist_ok=True)

services = {
    "user_service.py": '''from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import hash_password, verify_password


class UserService:

    @staticmethod
    def register(db: Session, full_name: str, email: str, password: str):
        existing_user = db.query(User).filter(User.email == email).first()

        if existing_user:
            raise ValueError("Email already registered")

        user = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password)
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, email: str, password: str):
        user = db.query(User).filter(User.email == email).first()

        if not user or not verify_password(password, user.hashed_password):
            return None

        if not user.is_active:
            return None

        return user
''',

    "booking_service.py": '''from datetime import date
from sqlalchemy.orm import Session
from app.models.booking import Booking


class BookingService:

    @staticmethod
    def check_availability(db: Session, car_id: int, start_date: date, end_date: date):
        if end_date <= start_date:
            raise ValueError("End date must be after start date")

        overlapping = db.query(Booking).filter(
            Booking.car_id == car_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.start_date < end_date,
            Booking.end_date > start_date
        ).first()

        return overlapping is None
''',

    "pricing_service.py": '''from decimal import Decimal


class PricingService:

    @staticmethod
    def calculate_rental_price(daily_rate: Decimal, days: int):
        if days <= 0:
            raise ValueError("Rental days must be greater than zero")

        return daily_rate * days

    @staticmethod
    def calculate_discount(amount: Decimal, discount_percentage: Decimal):
        if amount < 0 or not Decimal("0") <= discount_percentage <= Decimal("100"):
            raise ValueError("Invalid amount or discount percentage")

        return amount * discount_percentage / Decimal("100")
''',

    "coupon_service.py": '''from datetime import date
from sqlalchemy.orm import Session
from app.models.coupon import Coupon


class CouponService:

    @staticmethod
    def get_valid_coupon(db: Session, code: str):
        coupon = db.query(Coupon).filter(
            Coupon.code == code,
            Coupon.is_active == True,
            Coupon.start_date <= date.today(),
            Coupon.end_date >= date.today()
        ).first()

        return coupon
''',

    "payment_service.py": '''from sqlalchemy.orm import Session
from app.models.payment import Payment


class PaymentService:

    @staticmethod
    def get_payment(db: Session, payment_id: int):
        return db.query(Payment).filter(
            Payment.id == payment_id
        ).first()

    @staticmethod
    def update_status(db: Session, payment: Payment, status: str):
        payment.status = status
        db.commit()
        db.refresh(payment)
        return payment
''',

    "invoice_service.py": '''from sqlalchemy.orm import Session
from app.models.invoice import Invoice


class InvoiceService:

    @staticmethod
    def get_invoice(db: Session, invoice_id: int):
        return db.query(Invoice).filter(
            Invoice.id == invoice_id
        ).first()
''',

    "car_service.py": '''from sqlalchemy.orm import Session
from app.models.car import Car


class CarService:

    @staticmethod
    def get_available_cars(db: Session):
        return db.query(Car).filter(
            Car.status == "available",
            Car.rental_enabled == True
        ).all()

    @staticmethod
    def search_cars(db: Session, brand=None, fuel_type=None, transmission=None):
        query = db.query(Car)

        if brand:
            query = query.filter(Car.brand.ilike(f"%{brand}%"))

        if fuel_type:
            query = query.filter(Car.fuel_type == fuel_type)

        if transmission:
            query = query.filter(Car.transmission == transmission)

        return query.all()
'''
}

created = 0
skipped = 0

for filename, content in services.items():
    file_path = SERVICE_DIR / filename

    if file_path.exists():
        print(f"SKIPPED: {filename} already exists")
        skipped += 1
        continue

    file_path.write_text(content, encoding="utf-8")
    print(f"CREATED: {filename}")
    created += 1

print("\nBusiness service generation completed!")
print(f"Created: {created}")
print(f"Skipped: {skipped}")
