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
