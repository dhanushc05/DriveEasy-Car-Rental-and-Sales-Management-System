from sqlalchemy.orm import Session

from app.models.user import User
from app.models.staff import Staff
from app.models.branch import Branch
from app.utils.security import hash_password


class StaffService:

    @staticmethod
    def create_staff(db: Session, data):
        if db.query(User).filter(User.email == str(data.email).lower()).first():
            raise ValueError("Email address is already registered")

        if db.query(Staff).filter(
            Staff.employee_id == data.employee_id
        ).first():
            raise ValueError("Employee ID already exists")

        if data.branch_id is not None:
            branch = db.query(Branch).filter(
                Branch.id == data.branch_id
            ).first()
            if branch is None:
                raise ValueError("Branch not found")

        user = User(
            full_name=data.full_name,
            email=str(data.email).lower(),
            hashed_password=hash_password(data.password),
            role="staff",
            is_active=True
        )

        db.add(user)
        db.flush()

        staff = Staff(
            user_id=user.id,
            branch_id=data.branch_id,
            employee_id=data.employee_id,
            designation=data.designation,
            phone=data.phone
        )

        db.add(staff)
        db.commit()
        db.refresh(staff)

        return staff

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Staff).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, staff_id: int):
        return db.query(Staff).filter(Staff.id == staff_id).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: int):
        return db.query(Staff).filter(Staff.user_id == user_id).first()

    @staticmethod
    def update_admin(db: Session, staff: Staff, data):
        updates = data.model_dump(exclude_unset=True)

        full_name = updates.pop("full_name", None)
        is_active = updates.pop("is_active", None)

        for key, value in updates.items():
            setattr(staff, key, value)

        if full_name is not None:
            staff.user.full_name = full_name

        if is_active is not None:
            staff.user.is_active = is_active

        db.commit()
        db.refresh(staff)
        return staff

    @staticmethod
    def update_self(db: Session, staff: Staff, data):
        updates = data.model_dump(exclude_unset=True)

        for key, value in updates.items():
            setattr(staff, key, value)

        db.commit()
        db.refresh(staff)
        return staff
