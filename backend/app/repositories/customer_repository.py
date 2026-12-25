
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate


class CustomerRepository:

    @staticmethod
    def get_by_id(db: Session, customer_id: int):
        return db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: int):
        return db.query(Customer).filter(
            Customer.user_id == user_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Customer).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, customer_data: CustomerCreate):
        new_customer = Customer(**customer_data.model_dump())

        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)

        return new_customer

    @staticmethod
    def update(db: Session, customer: Customer, update_data: dict):
        for key, value in update_data.items():
            setattr(customer, key, value)

        db.commit()
        db.refresh(customer)

        return customer

    @staticmethod
    def delete(db: Session, customer: Customer):
        db.delete(customer)
        db.commit()
