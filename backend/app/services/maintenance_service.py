
from datetime import datetime, timezone, date
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.car import Car
from app.models.booking import Booking
from app.models.maintenance import Maintenance

from app.repositories.maintenance_repository import MaintenanceRepository


class MaintenanceService:

    VALID_STATUSES = [
        "scheduled",
        "in_progress",
        "completed",
        "cancelled"
    ]

    @staticmethod
    def _check_permission(current_user):
        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can manage maintenance."
            )

    @staticmethod
    def _check_booking_conflict(db: Session, car_id: int):
        today = date.today()

        booking = db.query(Booking).filter(
            Booking.car_id == car_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.end_date >= today
        ).first()

        if booking:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Cannot start maintenance. "
                    "This car has an active or upcoming booking."
                )
            )

    @staticmethod
    def create(db: Session, data, current_user):
        MaintenanceService._check_permission(current_user)

        car = db.query(Car).filter(
            Car.id == data.car_id
        ).first()

        if not car:
            raise HTTPException(
                status_code=404,
                detail="Car not found."
            )

        if data.status not in MaintenanceService.VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail="Invalid maintenance status."
            )

        if (
            data.next_service_date
            and data.next_service_date < data.service_date
        ):
            raise HTTPException(
                status_code=400,
                detail="Next service date cannot be before service date."
            )

        if data.status == "in_progress":

            MaintenanceService._check_booking_conflict(
                db, car.id
            )

            if car.status != "available":
                raise HTTPException(
                    status_code=409,
                    detail="Only available cars can enter maintenance."
                )

            car.status = "maintenance"

        maintenance_data = data.model_dump()

        maintenance_data["maintenance_number"] = (
            f"MT-{uuid4().hex[:10].upper()}"
        )

        if data.status == "completed":
            maintenance_data["completed_at"] = datetime.now(timezone.utc)

        return MaintenanceRepository.create(
            db, maintenance_data
        )

    @staticmethod
    def get_all(
        db: Session,
        current_user,
        skip: int = 0,
        limit: int = 100
    ):
        MaintenanceService._check_permission(current_user)

        return MaintenanceRepository.get_all(
            db, skip, limit
        )

    @staticmethod
    def get_by_id(
        db: Session,
        maintenance_id: int,
        current_user
    ):
        MaintenanceService._check_permission(current_user)

        maintenance = MaintenanceRepository.get_by_id(
            db, maintenance_id
        )

        if not maintenance:
            raise HTTPException(
                status_code=404,
                detail="Maintenance record not found."
            )

        return maintenance

    @staticmethod
    def update(
        db: Session,
        maintenance_id: int,
        data,
        current_user
    ):
        MaintenanceService._check_permission(current_user)

        maintenance = MaintenanceService.get_by_id(
            db, maintenance_id, current_user
        )

        update_data = data.model_dump(exclude_unset=True)

        new_status = update_data.get(
            "status", maintenance.status
        )

        if new_status not in MaintenanceService.VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail="Invalid maintenance status."
            )

        car = db.query(Car).filter(
            Car.id == maintenance.car_id
        ).first()

        if not car:
            raise HTTPException(
                status_code=404,
                detail="Associated car not found."
            )

        # Validate service dates.
        service_date = update_data.get(
            "service_date", maintenance.service_date
        )

        next_service_date = update_data.get(
            "next_service_date", maintenance.next_service_date
        )

        if (
            next_service_date
            and next_service_date < service_date
        ):
            raise HTTPException(
                status_code=400,
                detail="Next service date cannot be before service date."
            )

        # Start maintenance.
        if new_status == "in_progress":

            if maintenance.status != "in_progress":

                MaintenanceService._check_booking_conflict(
                    db, car.id
                )

                if car.status != "available":
                    raise HTTPException(
                        status_code=409,
                        detail="Only available cars can enter maintenance."
                    )

                car.status = "maintenance"

            update_data["completed_at"] = None

        # Complete maintenance.
        elif new_status == "completed":

            if maintenance.status != "completed":

                if car.status == "maintenance":
                    car.status = "available"

                update_data["completed_at"] = datetime.now(timezone.utc)

        # Cancel maintenance.
        elif new_status == "cancelled":

            if maintenance.status == "in_progress":

                if car.status == "maintenance":
                    car.status = "available"

            update_data["completed_at"] = None

        return MaintenanceRepository.update(
            db,
            maintenance,
            update_data
        )
