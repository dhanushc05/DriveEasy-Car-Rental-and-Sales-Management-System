
from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.car import Car
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.branch import Branch
from app.models.sales_order import SalesOrder

from app.repositories.sales_order_repository import SalesOrderRepository


class SalesService:

    VALID_STATUSES = [
        "pending",
        "confirmed",
        "completed",
        "cancelled"
    ]

    @staticmethod
    def _check_permission(current_user):
        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Only admin and staff can manage sales."
            )

    @staticmethod
    def _check_booking_conflict(db: Session, car_id: int):

        booking = db.query(Booking).filter(
            Booking.car_id == car_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.end_date >= date.today()
        ).first()

        if booking:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Cannot sell this car. "
                    "It has an active or upcoming booking."
                )
            )

    @staticmethod
    def _check_duplicate_sale(db: Session, car_id: int):

        existing_order = db.query(SalesOrder).filter(
            SalesOrder.car_id == car_id,
            SalesOrder.status.in_([
                "pending",
                "confirmed",
                "completed"
            ])
        ).first()

        if existing_order:
            raise HTTPException(
                status_code=409,
                detail="A sales order already exists for this car."
            )

    @staticmethod
    def _calculate_total(
        sale_price: Decimal,
        discount_amount: Decimal,
        tax_amount: Decimal
    ):

        if discount_amount > sale_price:
            raise HTTPException(
                status_code=400,
                detail="Discount cannot exceed sale price."
            )

        return sale_price - discount_amount + tax_amount

    @staticmethod
    def create(db: Session, data, current_user):

        SalesService._check_permission(current_user)

        customer = db.query(Customer).filter(
            Customer.id == data.customer_id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found."
            )

        branch = db.query(Branch).filter(
            Branch.id == data.branch_id
        ).first()

        if not branch:
            raise HTTPException(
                status_code=404,
                detail="Branch not found."
            )

        if not branch.is_active:
            raise HTTPException(
                status_code=400,
                detail="Selected branch is inactive."
            )

        car = db.query(Car).filter(
            Car.id == data.car_id
        ).first()

        if not car:
            raise HTTPException(
                status_code=404,
                detail="Car not found."
            )

        if not car.sales_enabled:
            raise HTTPException(
                status_code=400,
                detail="This car is not available for sale."
            )

        if car.branch_id != data.branch_id:
            raise HTTPException(
                status_code=400,
                detail="Car does not belong to the selected branch."
            )

        if car.status != "available":
            raise HTTPException(
                status_code=409,
                detail="Only available cars can be sold."
            )

        SalesService._check_booking_conflict(
            db, car.id
        )

        SalesService._check_duplicate_sale(
            db, car.id
        )

        sale_price = Decimal(str(car.sale_price or 0))

        if sale_price <= 0:
            raise HTTPException(
                status_code=400,
                detail="Valid car sale price is not configured."
            )

        total_amount = SalesService._calculate_total(
            sale_price,
            data.discount_amount,
            data.tax_amount
        )

        order_data = {
            "order_number": f"SO-{uuid4().hex[:10].upper()}",
            "customer_id": data.customer_id,
            "car_id": data.car_id,
            "branch_id": data.branch_id,
            "sale_price": sale_price,
            "discount_amount": data.discount_amount,
            "tax_amount": data.tax_amount,
            "total_amount": total_amount,
            "order_date": data.order_date,
            "delivery_date": data.delivery_date,
            "status": "pending",
            "notes": data.notes
        }

        return SalesOrderRepository.create(
            db, order_data
        )

    @staticmethod
    def get_all(
        db: Session,
        current_user,
        skip: int = 0,
        limit: int = 100
    ):

        SalesService._check_permission(current_user)

        return SalesOrderRepository.get_all(
            db, skip, limit
        )

    @staticmethod
    def get_by_id(
        db: Session,
        order_id: int,
        current_user
    ):

        SalesService._check_permission(current_user)

        order = SalesOrderRepository.get_by_id(
            db, order_id
        )

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Sales order not found."
            )

        return order

    @staticmethod
    def update(
        db: Session,
        order_id: int,
        data,
        current_user
    ):

        SalesService._check_permission(current_user)

        order = SalesService.get_by_id(
            db, order_id, current_user
        )

        if order.status in ["completed", "cancelled"]:
            raise HTTPException(
                status_code=409,
                detail="Completed or cancelled orders cannot be modified."
            )

        update_data = data.model_dump(
            exclude_unset=True
        )

        new_status = update_data.get(
            "status", order.status
        )

        if new_status not in SalesService.VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail="Invalid sales order status."
            )

        if "delivery_date" in update_data:
            delivery_date = update_data["delivery_date"]

            if delivery_date and delivery_date < order.order_date:
                raise HTTPException(
                    status_code=400,
                    detail="Delivery date cannot be before order date."
                )

        discount = update_data.get(
            "discount_amount", order.discount_amount
        )

        tax = update_data.get(
            "tax_amount", order.tax_amount
        )

        if (
            "discount_amount" in update_data
            or "tax_amount" in update_data
        ):
            update_data["total_amount"] = (
                SalesService._calculate_total(
                    order.sale_price,
                    discount,
                    tax
                )
            )

        car = db.query(Car).filter(
            Car.id == order.car_id
        ).first()

        if not car:
            raise HTTPException(
                status_code=404,
                detail="Associated car not found."
            )

        if new_status == "completed":

            if car.status != "available":
                raise HTTPException(
                    status_code=409,
                    detail="Car is not available for sale completion."
                )

            SalesService._check_booking_conflict(
                db, car.id
            )

            car.status = "sold"
            update_data["status"] = "completed"

        elif new_status == "cancelled":
            update_data["status"] = "cancelled"

        elif new_status == "confirmed":
            update_data["status"] = "confirmed"

        return SalesOrderRepository.update(
            db, order, update_data
        )
