
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.car import Car
from app.models.customer import Customer
from app.models.staff import Staff
from app.models.booking import Booking
from app.models.rental import Rental
from app.models.sales_order import SalesOrder
from app.models.payment import Payment


class DashboardService:

    @staticmethod
    def get_summary(db: Session):

        # Car statistics
        total_cars = db.query(Car).count()

        available_cars = db.query(Car).filter(
            Car.status == "available"
        ).count()

        rented_cars = db.query(Car).filter(
            Car.status == "rented"
        ).count()

        # Customer and staff statistics
        total_customers = db.query(Customer).count()
        total_staff = db.query(Staff).count()

        # Booking statistics
        total_bookings = db.query(Booking).count()

        pending_bookings = db.query(Booking).filter(
            Booking.status == "pending"
        ).count()

        confirmed_bookings = db.query(Booking).filter(
            Booking.status == "confirmed"
        ).count()

        completed_bookings = db.query(Booking).filter(
            Booking.status == "completed"
        ).count()

        cancelled_bookings = db.query(Booking).filter(
            Booking.status == "cancelled"
        ).count()

        # Rental statistics
        total_rentals = db.query(Rental).count()

        active_rentals = db.query(Rental).filter(
            Rental.status == "active"
        ).count()

        completed_rentals = db.query(Rental).filter(
            Rental.status == "completed"
        ).count()

        # Sales statistics
        total_sales_orders = db.query(SalesOrder).count()

        completed_sales = db.query(SalesOrder).filter(
            SalesOrder.status == "completed"
        ).count()

        # Payment statistics
        total_payments = db.query(Payment).count()

        successful_payments = db.query(Payment).filter(
            Payment.status == "success"
        ).count()

        pending_payments = db.query(Payment).filter(
            Payment.status == "pending"
        ).count()

        failed_payments = db.query(Payment).filter(
            Payment.status == "failed"
        ).count()

        # Actual collected revenue
        total_revenue = db.query(
            func.coalesce(func.sum(Payment.amount), 0)
        ).filter(
            Payment.status == "success"
        ).scalar()

        return {
            "cars": {
                "total": total_cars,
                "available": available_cars,
                "rented": rented_cars
            },
            "customers": {
                "total": total_customers
            },
            "staff": {
                "total": total_staff
            },
            "bookings": {
                "total": total_bookings,
                "pending": pending_bookings,
                "confirmed": confirmed_bookings,
                "completed": completed_bookings,
                "cancelled": cancelled_bookings
            },
            "rentals": {
                "total": total_rentals,
                "active": active_rentals,
                "completed": completed_rentals
            },
            "sales": {
                "total_orders": total_sales_orders,
                "completed": completed_sales
            },
            "payments": {
                "total": total_payments,
                "successful": successful_payments,
                "pending": pending_payments,
                "failed": failed_payments
            },
            "revenue": {
                "total_collected": float(total_revenue)
            }
        }
