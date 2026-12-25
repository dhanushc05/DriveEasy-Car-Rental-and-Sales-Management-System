
from sqlalchemy.orm import Session

from app.models.staff import Staff
from app.schemas.staff import StaffCreate


class StaffRepository:

    @staticmethod
    def get_by_id(db: Session, staff_id: int):
        return db.query(Staff).filter(
            Staff.id == staff_id
        ).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: int):
        return db.query(Staff).filter(
            Staff.user_id == user_id
        ).first()

    @staticmethod
    def get_by_employee_id(db: Session, employee_id: str):
        return db.query(Staff).filter(
            Staff.employee_id == employee_id
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Staff).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, staff_data: StaffCreate):
        new_staff = Staff(**staff_data.model_dump())

        db.add(new_staff)
        db.commit()
        db.refresh(new_staff)

        return new_staff

    @staticmethod
    def update(db: Session, staff: Staff, update_data: dict):
        for key, value in update_data.items():
            setattr(staff, key, value)

        db.commit()
        db.refresh(staff)

        return staff

    @staticmethod
    def delete(db: Session, staff: Staff):
        db.delete(staff)
        db.commit()
