
from sqlalchemy.orm import Session

from app.models.branch import Branch
from app.schemas.branch import BranchCreate


class BranchRepository:

    @staticmethod
    def get_by_id(db: Session, branch_id: int):
        return db.query(Branch).filter(
            Branch.id == branch_id
        ).first()

    @staticmethod
    def get_by_code(db: Session, branch_code: str):
        return db.query(Branch).filter(
            Branch.branch_code == branch_code
        ).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Branch).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, branch_data: BranchCreate):
        new_branch = Branch(**branch_data.model_dump())

        db.add(new_branch)
        db.commit()
        db.refresh(new_branch)

        return new_branch

    @staticmethod
    def update(db: Session, branch: Branch, update_data: dict):
        for key, value in update_data.items():
            setattr(branch, key, value)

        db.commit()
        db.refresh(branch)

        return branch

    @staticmethod
    def delete(db: Session, branch: Branch):
        db.delete(branch)
        db.commit()
