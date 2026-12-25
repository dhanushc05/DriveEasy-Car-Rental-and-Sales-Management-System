
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

schema_file = BASE_DIR / "app" / "schemas" / "staff.py"
service_file = BASE_DIR / "app" / "services" / "staff_service.py"
route_file = BASE_DIR / "app" / "routes" / "staff.py"

# Add the staff account schemas.
schema_text = '''

from pydantic import EmailStr


class StaffAccountCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    branch_id: int | None = None
    employee_id: str = Field(min_length=2, max_length=30)
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)


class StaffAdminUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    branch_id: int | None = None
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)
    is_active: bool | None = None


class StaffSelfUpdate(BaseModel):
    designation: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=15)
'''

existing_schema = schema_file.read_text(encoding="utf-8")

if "class StaffAccountCreate" not in existing_schema:
    if "from pydantic import BaseModel, ConfigDict, Field" not in existing_schema:
        raise RuntimeError("Unexpected staff schema imports. Please check app/schemas/staff.py")
    schema_file.write_text(existing_schema + schema_text, encoding="utf-8")


# Staff service.
service_code = '''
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
'''

service_file.write_text(service_code.strip() + "\n", encoding="utf-8")


# Staff API routes.
route_code = '''
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.models.staff import Staff
from app.schemas.staff import (
    StaffResponse,
    StaffAccountCreate,
    StaffAdminUpdate,
    StaffSelfUpdate
)
from app.services.staff_service import StaffService

router = APIRouter()


def staff_output(staff: Staff):
    return {
        "id": staff.id,
        "user_id": staff.user_id,
        "full_name": staff.user.full_name,
        "email": staff.user.email,
        "is_active": staff.user.is_active,
        "branch_id": staff.branch_id,
        "employee_id": staff.employee_id,
        "designation": staff.designation,
        "phone": staff.phone,
        "joining_date": staff.joining_date
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_staff(
    data: StaffAccountCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    try:
        staff = StaffService.create_staff(db, data)
        return staff_output(staff)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email or employee ID already exists"
        )


@router.get("/")
def get_all_staff(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    staff_members = StaffService.get_all(db, skip, limit)
    return [staff_output(staff) for staff in staff_members]


@router.get("/me")
def get_my_staff_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("staff"))
):
    staff = StaffService.get_by_user_id(db, current_user.id)

    if staff is None:
        raise HTTPException(status_code=404, detail="Staff profile not found")

    return staff_output(staff)


@router.patch("/me")
def update_my_staff_profile(
    data: StaffSelfUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("staff"))
):
    staff = StaffService.get_by_user_id(db, current_user.id)

    if staff is None:
        raise HTTPException(status_code=404, detail="Staff profile not found")

    try:
        staff = StaffService.update_self(db, staff, data)
        return staff_output(staff)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not update staff profile")


@router.get("/{staff_id}")
def get_staff_by_id(
    staff_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    staff = StaffService.get_by_id(db, staff_id)

    if staff is None:
        raise HTTPException(status_code=404, detail="Staff member not found")

    return staff_output(staff)


@router.patch("/{staff_id}")
def update_staff(
    staff_id: int,
    data: StaffAdminUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    staff = StaffService.get_by_id(db, staff_id)

    if staff is None:
        raise HTTPException(status_code=404, detail="Staff member not found")

    if data.branch_id is not None:
        from app.models.branch import Branch
        branch = db.query(Branch).filter(
            Branch.id == data.branch_id
        ).first()
        if branch is None:
            raise HTTPException(status_code=404, detail="Branch not found")

    try:
        staff = StaffService.update_admin(db, staff, data)
        return staff_output(staff)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Staff update failed")


@router.get("/health")
def staff_health():
    return {"status": "success", "module": "staff"}
'''

route_file.write_text(route_code.strip() + "\n", encoding="utf-8")

print("Staff Management implementation completed!")
print("Updated: app/schemas/staff.py")
print("Created: app/services/staff_service.py")
print("Updated: app/routes/staff.py")
