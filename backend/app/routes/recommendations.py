
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.customer import Customer

from app.schemas.recommendation import (
    RecommendationCreate,
    RecommendationResponse
)

from app.services.recommendation_service import RecommendationService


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
def recommendation_health():
    return {
        "status": "success",
        "module": "AI Car Recommendations"
    }


@router.post(
    "/generate",
    response_model=RecommendationResponse,
    status_code=201
)
def generate_recommendations(
    data: RecommendationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    try:
        return RecommendationService.generate_recommendations(
            db,
            customer_id,
            data.preferences
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get(
    "/my-recommendations",
    response_model=list[RecommendationResponse]
)
def get_my_recommendations(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user)

    return RecommendationService.get_customer_recommendations(
        db, customer_id
    )
