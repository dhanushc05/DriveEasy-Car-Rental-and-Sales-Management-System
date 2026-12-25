
from sqlalchemy.orm import Session

from app.models.sales_order import SalesOrder


class SalesOrderRepository:

    @staticmethod
    def get_by_id(db: Session, record_id: int):
        return db.query(SalesOrder).filter(
            SalesOrder.id == record_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return (
            db.query(SalesOrder)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def create(db: Session, data: dict):
        try:
            new_record = SalesOrder(**data)

            db.add(new_record)
            db.commit()
            db.refresh(new_record)

            return new_record

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def update(db: Session, record, update_data: dict):
        try:
            for key, value in update_data.items():
                setattr(record, key, value)

            db.commit()
            db.refresh(record)

            return record

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete(db: Session, record):
        try:
            db.delete(record)
            db.commit()

        except Exception:
            db.rollback()
            raise
