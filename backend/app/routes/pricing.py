
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.schemas.pricing_rule import (
    PricingRuleCreate,
    PricingRuleUpdate,
    PricingRuleResponse
)
from app.services.pricing_service import PricingService


router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "module": "Pricing Management"
    }


@router.post("/", response_model=PricingRuleResponse, status_code=201)
def create_pricing_rule(
    data: PricingRuleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return PricingService.create_rule(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/", response_model=list[PricingRuleResponse])
def list_pricing_rules(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    return PricingService.get_all(db, skip, limit)


@router.get("/{rule_id}", response_model=PricingRuleResponse)
def get_pricing_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    rule = PricingService.get_by_id(db, rule_id)

    if rule is None:
        raise HTTPException(status_code=404, detail="Pricing rule not found")

    return rule


@router.patch("/{rule_id}", response_model=PricingRuleResponse)
def update_pricing_rule(
    rule_id: int,
    data: PricingRuleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    rule = PricingService.get_by_id(db, rule_id)

    if rule is None:
        raise HTTPException(status_code=404, detail="Pricing rule not found")

    try:
        return PricingService.update_rule(db, rule, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete("/{rule_id}")
def delete_pricing_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    rule = PricingService.get_by_id(db, rule_id)

    if rule is None:
        raise HTTPException(status_code=404, detail="Pricing rule not found")

    PricingService.delete_rule(db, rule)

    return {"message": "Pricing rule deleted successfully"}


@router.get("/calculate/dynamic")
def calculate_dynamic_pricing(
    car_id: int,
    branch_id: int,
    daily_rate: Decimal,
    booking_date: date,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        result = PricingService.calculate_dynamic_price(
            db,
            car_id,
            branch_id,
            daily_rate,
            booking_date
        )
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
