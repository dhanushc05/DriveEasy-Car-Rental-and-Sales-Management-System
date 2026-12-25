
import uuid

from sqlalchemy.orm import Session, joinedload

from app.models.car_comparison import CarComparison
from app.models.car_comparison_item import CarComparisonItem
from app.models.car import Car
from app.models.customer import Customer


class CarComparisonService:

    @staticmethod
    def create_comparison(db: Session, customer_id: int, data):

        customer = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if customer is None:
            raise ValueError("Customer not found")

        comparison = CarComparison(
            comparison_number=f"CMP-{uuid.uuid4().hex[:10].upper()}",
            customer_id=customer_id,
            title=data.title
        )

        try:
            db.add(comparison)
            db.commit()
            db.refresh(comparison)
            return comparison
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_by_id(db: Session, comparison_id: int):
        return db.query(CarComparison).options(
            joinedload(CarComparison.customer)
        ).filter(
            CarComparison.id == comparison_id
        ).first()

    @staticmethod
    def get_customer_comparisons(
        db: Session, customer_id: int
    ):
        return db.query(CarComparison).filter(
            CarComparison.customer_id == customer_id
        ).order_by(
            CarComparison.created_at.desc()
        ).all()

    @staticmethod
    def add_car(
        db: Session, comparison_id: int, customer_id: int, car_id: int
    ):

        comparison = db.query(CarComparison).filter(
            CarComparison.id == comparison_id,
            CarComparison.customer_id == customer_id
        ).first()

        if comparison is None:
            raise ValueError("Comparison not found")

        car = db.query(Car).filter(
            Car.id == car_id
        ).first()

        if car is None:
            raise ValueError("Car not found")

        existing_item = db.query(CarComparisonItem).filter(
            CarComparisonItem.comparison_id == comparison_id,
            CarComparisonItem.car_id == car_id
        ).first()

        if existing_item:
            raise ValueError("Car already exists in this comparison")

        item = CarComparisonItem(
            comparison_id=comparison_id,
            car_id=car_id
        )

        try:
            db.add(item)
            db.commit()
            db.refresh(item)
            return item
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_comparison_details(
        db: Session, comparison_id: int, customer_id: int
    ):

        comparison = db.query(CarComparison).filter(
            CarComparison.id == comparison_id,
            CarComparison.customer_id == customer_id
        ).first()

        if comparison is None:
            raise ValueError("Comparison not found")

        items = db.query(CarComparisonItem).options(
            joinedload(CarComparisonItem.car)
        ).filter(
            CarComparisonItem.comparison_id == comparison_id
        ).all()

        return {
            "comparison": comparison,
            "cars": [item.car for item in items]
        }

    @staticmethod
    def remove_car(
        db: Session, comparison_id: int, customer_id: int, car_id: int
    ):

        comparison = db.query(CarComparison).filter(
            CarComparison.id == comparison_id,
            CarComparison.customer_id == customer_id
        ).first()

        if comparison is None:
            raise ValueError("Comparison not found")

        item = db.query(CarComparisonItem).filter(
            CarComparisonItem.comparison_id == comparison_id,
            CarComparisonItem.car_id == car_id
        ).first()

        if item is None:
            raise ValueError("Car not found in this comparison")

        try:
            db.delete(item)
            db.commit()
            return True
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete_comparison(
        db: Session, comparison_id: int, customer_id: int
    ):

        comparison = db.query(CarComparison).filter(
            CarComparison.id == comparison_id,
            CarComparison.customer_id == customer_id
        ).first()

        if comparison is None:
            raise ValueError("Comparison not found")

        try:
            db.delete(comparison)
            db.commit()
            return True
        except Exception:
            db.rollback()
            raise
