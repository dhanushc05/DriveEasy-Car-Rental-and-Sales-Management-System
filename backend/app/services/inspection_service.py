from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.inspection import Inspection
from app.models.rental import Rental
from app.models.booking import Booking
from app.models.staff import Staff
from app.models.customer import Customer
from app.repositories.inspection_repository import InspectionRepository


class InspectionService:

    @staticmethod
    def _check_rental_access(db: Session, rental, current_user):

        if rental is None:
            raise HTTPException(
                status_code=404,
                detail="Rental not found"
            )

        booking = db.query(Booking).filter(
            Booking.id == rental.booking_id
        ).first()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Related booking not found"
            )

        if current_user.role == "admin":
            return booking

        if current_user.role == "staff":
            staff = db.query(Staff).filter(
                Staff.user_id == current_user.id
            ).first()

            if (
                staff is None
                or staff.branch_id is None
                or staff.branch_id != booking.pickup_branch_id
            ):
                raise HTTPException(
                    status_code=403,
                    detail="You cannot access this rental"
                )

            return booking

        if current_user.role == "customer":
            customer = db.query(Customer).filter(
                Customer.user_id == current_user.id
            ).first()

            if (
                customer is None
                or customer.id != booking.customer_id
            ):
                raise HTTPException(
                    status_code=403,
                    detail="You cannot access this rental"
                )

            return booking

        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

    @staticmethod
    def create(db: Session, data, current_user):

        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can create inspections"
            )

        rental = db.query(Rental).filter(
            Rental.id == data.rental_id
        ).first()

        if rental is None:
            raise HTTPException(
                status_code=404,
                detail="Rental not found"
            )

        booking = InspectionService._check_rental_access(
            db, rental, current_user
        )

        if booking.car_id != data.car_id:
            raise HTTPException(
                status_code=400,
                detail="Car does not match the selected rental"
            )

        if (
            data.inspection_type == "pickup"
            and rental.status != "active"
        ):
            raise HTTPException(
                status_code=400,
                detail="Pickup inspection requires an active rental"
            )

        if (
            data.inspection_type == "return"
            and rental.status != "completed"
        ):
            raise HTTPException(
                status_code=400,
                detail="Return inspection requires a completed rental"
            )

        existing = db.query(Inspection).filter(
            Inspection.rental_id == data.rental_id,
            Inspection.inspection_type == data.inspection_type
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"{data.inspection_type.title()} inspection already exists"
            )

        staff_id = None

        if current_user.role == "staff":
            staff = db.query(Staff).filter(
                Staff.user_id == current_user.id
            ).first()

            if staff is None:
                raise HTTPException(
                    status_code=403,
                    detail="Staff profile not found"
                )

            staff_id = staff.id

        inspection_data = data.model_dump()

        inspection_data["inspection_number"] = (
            f"IN-{uuid4().hex[:10].upper()}"
        )

        inspection_data["staff_id"] = staff_id
        inspection_data["status"] = "completed"

        return InspectionRepository.create(
            db, inspection_data
        )

    @staticmethod
    def get_by_id(db: Session, inspection_id: int, current_user):

        inspection = InspectionRepository.get_by_id(
            db, inspection_id
        )

        if inspection is None:
            raise HTTPException(
                status_code=404,
                detail="Inspection not found"
            )

        if inspection.rental_id is None:
            if current_user.role != "admin":
                raise HTTPException(
                    status_code=403,
                    detail="Access denied"
                )

            return inspection

        rental = db.query(Rental).filter(
            Rental.id == inspection.rental_id
        ).first()

        InspectionService._check_rental_access(
            db, rental, current_user
        )

        return inspection

    @staticmethod
    def get_all(db: Session, current_user):

        if current_user.role == "admin":
            return InspectionRepository.get_all(db)

        if current_user.role == "staff":
            staff = db.query(Staff).filter(
                Staff.user_id == current_user.id
            ).first()

            if staff is None or staff.branch_id is None:
                raise HTTPException(
                    status_code=403,
                    detail="Staff branch assignment is required"
                )

            return db.query(Inspection).join(
                Rental, Inspection.rental_id == Rental.id
            ).join(
                Booking, Rental.booking_id == Booking.id
            ).filter(
                Booking.pickup_branch_id == staff.branch_id
            ).all()

        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

    @staticmethod
    def get_customer_inspections(db: Session, current_user):

        if current_user.role != "customer":
            raise HTTPException(
                status_code=403,
                detail="Customer access only"
            )

        customer = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer profile not found"
            )

        return db.query(Inspection).join(
            Rental, Inspection.rental_id == Rental.id
        ).join(
            Booking, Rental.booking_id == Booking.id
        ).filter(
            Booking.customer_id == customer.id
        ).all()

    @staticmethod
    def update(db: Session, inspection_id: int, data, current_user):

        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can update inspections"
            )

        inspection = InspectionService.get_by_id(
            db, inspection_id, current_user
        )

        update_data = data.model_dump(
            exclude_unset=True
        )

        if not update_data:
            return inspection

        try:
            for key, value in update_data.items():
                setattr(inspection, key, value)

            db.commit()
            db.refresh(inspection)

            return inspection

        except Exception:
            db.rollback()
            raise