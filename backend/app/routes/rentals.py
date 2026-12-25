from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import require_roles
from app.models.customer import Customer
from app.models.booking import Booking
from app.models.staff import Staff
from app.schemas.rental import RentalStart, RentalReturn, RentalResponse
from app.services.rental_service import RentalService

router = APIRouter()


@router.get("/health")
def route_health():
    return {"status": "success", "module": "Rental Management"}


@router.post(
    "/",
    response_model=RentalResponse,
    status_code=status.HTTP_201_CREATED
)
def start_rental(
    data: RentalStart,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    try:
        return RentalService.start_rental(db, current_user, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me", response_model=list[RentalResponse])
def my_rentals(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return RentalService.get_customer_rentals(db, customer.id)


@router.get("/", response_model=list[RentalResponse])
def list_rentals(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    if current_user.role == "admin":
        return RentalService.get_all(db, skip, limit)

    try:
        branch_id = RentalService.get_staff_branch(db, current_user)
        return RentalService.get_branch_rentals(
            db, branch_id, skip, limit
        )
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc))


@router.get("/{rental_id}", response_model=RentalResponse)
def get_rental(
    rental_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff", "customer"))
):
    rental = RentalService.get_by_id(db, rental_id)

    if rental is None:
        raise HTTPException(status_code=404, detail="Rental not found")

    booking = db.query(Booking).filter(
        Booking.id == rental.booking_id
    ).first()

    if current_user.role == "customer":
        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if customer is None or booking.customer_id != customer.id:
            raise HTTPException(status_code=403, detail="Access denied")

    elif current_user.role == "staff":
        try:
            branch_id = RentalService.get_staff_branch(db, current_user)
        except ValueError as exc:
            raise HTTPException(status_code=403, detail=str(exc))

        if booking.pickup_branch_id != branch_id:
            raise HTTPException(status_code=403, detail="Access denied")

    return rental


@router.patch("/{rental_id}/return", response_model=RentalResponse)
def return_rental(
    rental_id: int,
    data: RentalReturn,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    try:
        return RentalService.return_rental(
            db, current_user, rental_id, data
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
