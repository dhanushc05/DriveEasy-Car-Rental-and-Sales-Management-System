from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies.auth import require_roles, get_current_user
from app.models.user import User
from app.schemas.branch import BranchCreate, BranchUpdate, BranchResponse
from app.services.branch_service import BranchService

router = APIRouter()


@router.post("/", response_model=BranchResponse, status_code=status.HTTP_201_CREATED)
def create_branch(
    data: BranchCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    try:
        return BranchService.create(db, data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Branch code already exists")


@router.get("/", response_model=list[BranchResponse])
def get_branches(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    return BranchService.get_all(db, skip, limit)


@router.get("/me")
def get_my_branch(
    db: Session = Depends(get_db),
    staff_user: User = Depends(require_roles("staff"))
):
    from app.services.staff_service import StaffService

    staff = StaffService.get_by_user_id(db, staff_user.id)

    if staff is None or staff.branch_id is None:
        raise HTTPException(status_code=404, detail="No branch assigned")

    branch = BranchService.get_by_id(db, staff.branch_id)

    if branch is None:
        raise HTTPException(status_code=404, detail="Branch not found")

    return branch


@router.get("/{branch_id}", response_model=BranchResponse)
def get_branch(
    branch_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    branch = BranchService.get_by_id(db, branch_id)

    if branch is None:
        raise HTTPException(status_code=404, detail="Branch not found")

    return branch


@router.patch("/{branch_id}", response_model=BranchResponse)
def update_branch(
    branch_id: int,
    data: BranchUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    branch = BranchService.get_by_id(db, branch_id)

    if branch is None:
        raise HTTPException(status_code=404, detail="Branch not found")

    try:
        return BranchService.update(db, branch, data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Branch update conflict")
