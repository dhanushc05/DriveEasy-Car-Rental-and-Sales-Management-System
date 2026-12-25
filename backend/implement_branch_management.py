
from pathlib import Path

BASE = Path(__file__).resolve().parent

schema_file = BASE / "app/schemas/branch.py"
service_file = BASE / "app/services/branch_service.py"
route_file = BASE / "app/routes/branches.py"

service_code = '''
from sqlalchemy.orm import Session
from app.models.branch import Branch
from app.models.staff import Staff


class BranchService:

    @staticmethod
    def create(db: Session, data):
        code = data.branch_code.strip().upper()

        existing = db.query(Branch).filter(
            Branch.branch_code == code
        ).first()

        if existing:
            raise ValueError("Branch code already exists")

        branch = Branch(
            **{
                **data.model_dump(),
                "branch_code": code
            }
        )

        db.add(branch)
        db.commit()
        db.refresh(branch)
        return branch

    @staticmethod
    def get_all(db: Session, skip=0, limit=100):
        return db.query(Branch).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, branch_id: int):
        return db.query(Branch).filter(
            Branch.id == branch_id
        ).first()

    @staticmethod
    def update(db: Session, branch: Branch, data):
        updates = data.model_dump(exclude_unset=True)

        if "branch_code" in updates and updates["branch_code"]:
            code = updates["branch_code"].strip().upper()

            duplicate = db.query(Branch).filter(
                Branch.branch_code == code,
                Branch.id != branch.id
            ).first()

            if duplicate:
                raise ValueError("Branch code already exists")

            updates["branch_code"] = code

        if updates.get("is_active") is False:
            assigned_staff = db.query(Staff).filter(
                Staff.branch_id == branch.id
            ).count()

            if assigned_staff:
                raise ValueError(
                    "Cannot deactivate branch while staff are assigned"
                )

        for key, value in updates.items():
            setattr(branch, key, value)

        db.commit()
        db.refresh(branch)
        return branch
'''

route_code = '''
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
'''

service_file.write_text(service_code.strip() + "\n", encoding="utf-8")
route_file.write_text(route_code.strip() + "\n", encoding="utf-8")

print("Branch Management implementation completed!")
print("Updated: app/routes/branches.py")
print("Created: app/services/branch_service.py")
print("Existing branch schemas and database preserved.")
