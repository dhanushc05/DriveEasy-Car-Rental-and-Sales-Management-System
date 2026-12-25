
from sqlalchemy.orm import Session

from app.models.car import Car
from app.schemas.car import CarCreate


class CarRepository:

    @staticmethod
    def get_by_id(db: Session, car_id: int):
        return db.query(Car).filter(
            Car.id == car_id
        ).first()

    @staticmethod
    def get_by_registration(db: Session, registration_number: str):
        return db.query(Car).filter(
            Car.registration_number == registration_number
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Car).offset(skip).limit(limit).all()

    @staticmethod
    def get_available_cars(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Car).filter(
            Car.status == "available",
            Car.rental_enabled == True
        ).offset(skip).limit(limit).all()

    @staticmethod
    def search_cars(
        db: Session,
        brand: str | None = None,
        fuel_type: str | None = None,
        transmission: str | None = None,
        min_price=None,
        max_price=None,
    ):
        query = db.query(Car)

        if brand:
            query = query.filter(Car.brand.ilike(f"%{brand}%"))

        if fuel_type:
            query = query.filter(Car.fuel_type == fuel_type)

        if transmission:
            query = query.filter(Car.transmission == transmission)

        if min_price is not None:
            query = query.filter(Car.price_per_day >= min_price)

        if max_price is not None:
            query = query.filter(Car.price_per_day <= max_price)

        return query.all()

    @staticmethod
    def create(db: Session, car_data: CarCreate):
        new_car = Car(**car_data.model_dump())

        db.add(new_car)
        db.commit()
        db.refresh(new_car)

        return new_car

    @staticmethod
    def update(db: Session, car: Car, update_data: dict):
        for key, value in update_data.items():
            setattr(car, key, value)

        db.commit()
        db.refresh(car)

        return car

    @staticmethod
    def delete(db: Session, car: Car):
        db.delete(car)
        db.commit()
