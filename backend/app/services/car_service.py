from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.car import Car
from app.models.branch import Branch
from app.models.car_image import CarImage


class CarService:

    @staticmethod
    def create(db: Session, data):
        branch = db.query(Branch).filter(
            Branch.id == data.branch_id,
            Branch.is_active == True
        ).first()

        if branch is None:
            raise ValueError("Active branch not found")

        registration = data.registration_number.strip().upper()

        if db.query(Car).filter(
            Car.registration_number == registration
        ).first():
            raise ValueError("Registration number already exists")

        values = data.model_dump()
        values["registration_number"] = registration

        car = Car(**values)
        db.add(car)
        db.commit()
        db.refresh(car)

        return car

    @staticmethod
    def get_by_id(db: Session, car_id: int):
        return db.query(Car).filter(Car.id == car_id).first()

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Car).offset(skip).limit(limit).all()

    @staticmethod
    def get_customer_cars(db: Session, skip=0, limit=100):
        return db.query(Car).filter(
            Car.status == "available",
            (Car.rental_enabled == True) | (Car.sales_enabled == True)
        ).offset(skip).limit(limit).all()

    @staticmethod
    def search(
        db: Session,
        brand=None,
        fuel_type=None,
        transmission=None,
        min_price=None,
        max_price=None,
        branch_id=None,
        purpose=None
    ):
        query = db.query(Car).filter(Car.status == "available")

        if purpose == "rental":
            query = query.filter(Car.rental_enabled == True)
        elif purpose == "sales":
            query = query.filter(Car.sales_enabled == True)
        elif purpose is None:
            query = query.filter(
                (Car.rental_enabled == True) | (Car.sales_enabled == True)
            )

        if brand:
            query = query.filter(Car.brand.ilike(f"%{brand}%"))

        if fuel_type:
            query = query.filter(Car.fuel_type.ilike(f"%{fuel_type}%"))

        if transmission:
            query = query.filter(
                Car.transmission.ilike(f"%{transmission}%")
            )

        if min_price is not None:
            query = query.filter(Car.price_per_day >= min_price)

        if max_price is not None:
            query = query.filter(Car.price_per_day <= max_price)

        if branch_id is not None:
            query = query.filter(Car.branch_id == branch_id)

        return query.all()

    @staticmethod
    def update(db: Session, car: Car, data):
        updates = data.model_dump(exclude_unset=True)

        if "branch_id" in updates and updates["branch_id"] is not None:
            branch = db.query(Branch).filter(
                Branch.id == updates["branch_id"],
                Branch.is_active == True
            ).first()

            if branch is None:
                raise ValueError("Active branch not found")

        if "registration_number" in updates:
            registration = updates["registration_number"].strip().upper()

            duplicate = db.query(Car).filter(
                Car.registration_number == registration,
                Car.id != car.id
            ).first()

            if duplicate:
                raise ValueError("Registration number already exists")

            updates["registration_number"] = registration

        for key, value in updates.items():
            setattr(car, key, value)

        db.commit()
        db.refresh(car)
        return car

    @staticmethod
    def delete(db: Session, car: Car):
        db.delete(car)
        db.commit()

    @staticmethod
    def get_images(db: Session, car_id: int):
        return db.query(CarImage).filter(
            CarImage.car_id == car_id
        ).order_by(CarImage.display_order, CarImage.id).all()

    @staticmethod
    def add_image(db: Session, car_id, image_url, is_primary, display_order):
        if is_primary:
            db.query(CarImage).filter(
                CarImage.car_id == car_id
            ).update({"is_primary": False})

        image = CarImage(
            car_id=car_id,
            image_url=image_url,
            is_primary=is_primary,
            display_order=display_order
        )

        db.add(image)
        db.commit()
        db.refresh(image)
        return image