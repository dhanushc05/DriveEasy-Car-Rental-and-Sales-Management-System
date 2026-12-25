
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user

from app.models.user import User
from app.models.customer import Customer

from app.schemas.review import (
    ReviewCreate,
    ReviewUpdate,
    ReviewModeration,
    ReviewResponse
)

from app.services.review_service import ReviewService


router = APIRouter()


def get_customer_id(db: Session, user_id: int):
    customer = db.query(Customer).filter(
        Customer.user_id == user_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return customer.id


def check_admin(current_user: User):
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )


@router.get("/health")
def route_health():
    return {"status": "success", "module": "reviews"}


# Create review
@router.post("/", response_model=ReviewResponse, status_code=201)
def create_review(
    data: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user.id)

    try:
        return ReviewService.create_review(
            db, customer_id, data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Get logged-in customer's reviews
@router.get("/my-reviews", response_model=list[ReviewResponse])
def get_my_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user.id)

    return ReviewService.get_customer_reviews(
        db, customer_id
    )


# Get approved reviews for a car
@router.get("/car/{car_id}", response_model=list[ReviewResponse])
def get_car_reviews(
    car_id: int,
    db: Session = Depends(get_db)
):
    return ReviewService.get_car_reviews(db, car_id)


# Get average rating for a car
@router.get("/car/{car_id}/rating")
def get_car_average_rating(
    car_id: int,
    db: Session = Depends(get_db)
):
    return ReviewService.get_car_average_rating(db, car_id)


# Admin: Get all reviews
@router.get("/", response_model=list[ReviewResponse])
def get_all_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    return ReviewService.get_all_reviews(db)


# Update own review
@router.patch("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    data: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user.id)

    try:
        return ReviewService.update_review(
            db, review_id, customer_id, data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Delete own review
@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer_id = get_customer_id(db, current_user.id)

    try:
        return ReviewService.delete_review(
            db, review_id, customer_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# Admin: Approve or reject review
@router.patch("/{review_id}/moderate", response_model=ReviewResponse)
def moderate_review(
    review_id: int,
    data: ReviewModeration,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_admin(current_user)

    try:
        return ReviewService.moderate_review(
            db, review_id, data.status
        )
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
