from sqlalchemy.orm import Session

from app.models.car_comparison import CarComparison


class CarComparisonRepository:

    @staticmethod
    def get_by_id(db: Session, record_id: int):
        return db.query(CarComparison).filter(
            CarComparison.id == record_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(CarComparison).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, data: dict):
        new_record = CarComparison(**data)

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return new_record

    @staticmethod
    def update(db: Session, record, update_data: dict):
        for key, value in update_data.items():
            setattr(record, key, value)

        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def delete(db: Session, record):
        db.delete(record)
        db.commit()
