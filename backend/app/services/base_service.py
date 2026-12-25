from sqlalchemy.orm import Session


class BaseService:

    def __init__(self, model):
        self.model = model

    def get_by_id(self, db: Session, record_id: int):
        return db.query(self.model).filter(
            self.model.id == record_id
        ).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 100):
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, data):
        record_data = data.model_dump()
        new_record = self.model(**record_data)

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return new_record

    def update(self, db: Session, record, data):
        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(record, key, value)

        db.commit()
        db.refresh(record)

        return record

    def delete(self, db: Session, record):
        db.delete(record)
        db.commit()
