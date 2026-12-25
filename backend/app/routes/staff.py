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
