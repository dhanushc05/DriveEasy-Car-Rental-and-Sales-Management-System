
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.damage import Damage
from app.repositories.damage_repository import DamageRepository
from app.services.inspection_service import InspectionService


class DamageService:

    VALID_SEVERITIES = [
        "minor",
        "moderate",
        "major",
        "critical"
    ]

    VALID_STATUSES = [
        "reported",
        "under_repair",
        "resolved"
    ]

    @staticmethod
    def create(db: Session, data, current_user):

        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can report damage"
            )

        inspection = InspectionService.get_by_id(
            db,
            data.inspection_id,
            current_user
        )

        if data.severity not in DamageService.VALID_SEVERITIES:
            raise HTTPException(
                status_code=400,
                detail="Invalid damage severity"
            )

        if data.status not in DamageService.VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail="Invalid damage status"
            )

        damage_data = data.model_dump()

        if damage_data["status"] == "resolved":
            damage_data["resolved_at"] = datetime.now(timezone.utc)

        return DamageRepository.create(db, damage_data)

    @staticmethod
    def get_by_id(db: Session, damage_id: int, current_user):

        damage = DamageRepository.get_by_id(db, damage_id)

        if not damage:
            raise HTTPException(
                status_code=404,
                detail="Damage record not found"
            )

        InspectionService.get_by_id(
            db,
            damage.inspection_id,
            current_user
        )

        return damage

    @staticmethod
    def get_all(db: Session, current_user):

        if current_user.role == "admin":
            return DamageRepository.get_all(db)

        if current_user.role not in ["staff", "customer"]:
            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )

        damages = DamageRepository.get_all(db)
        accessible_damages = []

        for damage in damages:
            try:
                InspectionService.get_by_id(
                    db,
                    damage.inspection_id,
                    current_user
                )
                accessible_damages.append(damage)

            except HTTPException:
                continue

        return accessible_damages

    @staticmethod
    def get_by_inspection(
        db: Session,
        inspection_id: int,
        current_user
    ):

        InspectionService.get_by_id(
            db,
            inspection_id,
            current_user
        )

        return db.query(Damage).filter(
            Damage.inspection_id == inspection_id
        ).all()

    @staticmethod
    def update(
        db: Session,
        damage_id: int,
        data,
        current_user
    ):

        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can update damage records"
            )

        damage = DamageService.get_by_id(
            db,
            damage_id,
            current_user
        )

        update_data = data.model_dump(exclude_unset=True)

        if (
            "severity" in update_data
            and update_data["severity"] not in DamageService.VALID_SEVERITIES
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid damage severity"
            )

        if (
            "status" in update_data
            and update_data["status"] not in DamageService.VALID_STATUSES
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid damage status"
            )

        if update_data.get("status") == "resolved":
            update_data["resolved_at"] = datetime.now(timezone.utc)

        elif update_data.get("status") in ["reported", "under_repair"]:
            update_data["resolved_at"] = None

        return DamageRepository.update(
            db,
            damage,
            update_data
        )
