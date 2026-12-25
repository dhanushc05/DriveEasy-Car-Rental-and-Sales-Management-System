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
