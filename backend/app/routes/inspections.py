from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.inspection import (
    InspectionCreate,
    InspectionUpdate,
    InspectionResponse
)
from app.services.inspection_service import InspectionService


router = APIRouter()


@router.get("/health")
def inspection_health():
    return {"status": "success", "module": "Inspection Management"}


@router.post(
    "/",
    response_model=InspectionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_inspection(
    data: InspectionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return InspectionService.create(db, data, current_user)


@router.get("/me", response_model=list[InspectionResponse])
def get_my_inspections(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return InspectionService.get_customer_inspections(
        db, current_user
    )


@router.get("/", response_model=list[InspectionResponse])
def get_all_inspections(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return InspectionService.get_all(db, current_user)


@router.get("/{inspection_id}", response_model=InspectionResponse)
def get_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return InspectionService.get_by_id(
        db, inspection_id, current_user
    )


@router.patch("/{inspection_id}", response_model=InspectionResponse)
def update_inspection(
    inspection_id: int,
    data: InspectionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return InspectionService.update(
        db, inspection_id, data, current_user
    )