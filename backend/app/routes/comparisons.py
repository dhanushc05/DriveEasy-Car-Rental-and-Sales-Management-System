
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.customer import Customer

from app.schemas.car_comparison import (
    CarComparisonCreate,
    CarComparisonResponse
)
from app.schemas.car_comparison_item import (
    CarComparisonItemResponse
)
from app.services.car_comparison_service import CarComparisonService


router = APIRouter()


def get_customer_id(db: Session, current_user):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return customer.id


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "module": "Car Comparison"
    }


@router.post("/", response_model=CarComparisonResponse, status_code=201)
def create_comparison(
    data: CarComparisonCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        return CarComparisonService.create_comparison(
            db, customer_id, data
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/", response_model=list[CarComparisonResponse])
def get_my_comparisons(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    return CarComparisonService.get_customer_comparisons(
        db, customer_id
    )


@router.post(
    "/{comparison_id}/cars",
    response_model=CarComparisonItemResponse,
    status_code=201
)
def add_car_to_comparison(
    comparison_id: int,
    car_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        return CarComparisonService.add_car(
            db, comparison_id, customer_id, car_id
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{comparison_id}")
def get_comparison_details(
    comparison_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        return CarComparisonService.get_comparison_details(
            db, comparison_id, customer_id
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/{comparison_id}/cars/{car_id}")
def remove_car_from_comparison(
    comparison_id: int,
    car_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        CarComparisonService.remove_car(
            db, comparison_id, customer_id, car_id
        )
        return {
            "message": "Car removed from comparison successfully"
        }
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/{comparison_id}")
def delete_comparison(
    comparison_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        CarComparisonService.delete_comparison(
            db, comparison_id, customer_id
        )
        return {"message": "Comparison deleted successfully"}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
