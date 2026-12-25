
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user

from app.schemas.maintenance import (
    MaintenanceCreate,
    MaintenanceUpdate,
    MaintenanceResponse
)

from app.services.maintenance_service import MaintenanceService


router = APIRouter()


@router.get("/health")
def maintenance_health():
    return {
        "status": "success",
        "module": "Maintenance Management"
    }


@router.post(
    "/",
    response_model=MaintenanceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_maintenance(
    data: MaintenanceCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return MaintenanceService.create(
        db, data, current_user
    )


@router.get("/", response_model=list[MaintenanceResponse])
def get_all_maintenance(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return MaintenanceService.get_all(
        db, current_user, skip, limit
    )


@router.get("/{maintenance_id}", response_model=MaintenanceResponse)
def get_maintenance_by_id(
    maintenance_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return MaintenanceService.get_by_id(
        db, maintenance_id, current_user
    )


@router.patch("/{maintenance_id}", response_model=MaintenanceResponse)
def update_maintenance(
    maintenance_id: int,
    data: MaintenanceUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return MaintenanceService.update(
        db, maintenance_id, data, current_user
    )
