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
