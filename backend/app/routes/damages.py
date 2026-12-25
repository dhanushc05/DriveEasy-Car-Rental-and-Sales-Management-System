
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.damage import (
    DamageCreate,
    DamageUpdate,
    DamageResponse
)
from app.services.damage_service import DamageService

router = APIRouter()


@router.get("/health")
def damage_health():
    return {
        "status": "success",
        "module": "Damage Management"
    }


@router.post(
    "/",
    response_model=DamageResponse,
    status_code=status.HTTP_201_CREATED
)
def create_damage(
    data: DamageCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return DamageService.create(db, data, current_user)


@router.get("/", response_model=list[DamageResponse])
def get_all_damages(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return DamageService.get_all(db, current_user)


@router.get(
    "/inspection/{inspection_id}",
    response_model=list[DamageResponse]
)
def get_damages_by_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return DamageService.get_by_inspection(
        db, inspection_id, current_user
    )


@router.get("/{damage_id}", response_model=DamageResponse)
def get_damage(
    damage_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return DamageService.get_by_id(
        db, damage_id, current_user
    )


@router.patch("/{damage_id}", response_model=DamageResponse)
def update_damage(
    damage_id: int,
    data: DamageUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return DamageService.update(
        db, damage_id, data, current_user
    )
