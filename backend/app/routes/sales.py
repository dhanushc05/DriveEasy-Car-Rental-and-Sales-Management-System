
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user

from app.schemas.sales_order import (
    SalesOrderCreate,
    SalesOrderUpdate,
    SalesOrderResponse
)

from app.services.sales_service import SalesService


router = APIRouter()


@router.get("/health")
def sales_health():
    return {
        "status": "success",
        "module": "Sales Management"
    }


@router.post(
    "/",
    response_model=SalesOrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_sales_order(
    data: SalesOrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return SalesService.create(
        db, data, current_user
    )


@router.get(
    "/",
    response_model=list[SalesOrderResponse]
)
def get_all_sales_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return SalesService.get_all(
        db, current_user, skip, limit
    )


@router.get(
    "/{order_id}",
    response_model=SalesOrderResponse
)
def get_sales_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return SalesService.get_by_id(
        db, order_id, current_user
    )


@router.patch(
    "/{order_id}",
    response_model=SalesOrderResponse
)
def update_sales_order(
    order_id: int,
    data: SalesOrderUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return SalesService.update(
        db, order_id, data, current_user
    )
