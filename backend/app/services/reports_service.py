
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.models.booking import Booking
from app.models.rental import Rental
from app.models.sales_order import SalesOrder
from app.models.payment import Payment
from app.models.invoice import Invoice
from app.models.audit_log import AuditLog


class ReportsService:

    @staticmethod
    def get_booking_report(db: Session):
        return {
            "total_bookings": db.query(Booking).count(),
            "pending": db.query(Booking).filter(
                Booking.status == "pending"
            ).count(),
            "confirmed": db.query(Booking).filter(
                Booking.status == "confirmed"
            ).count(),
            "completed": db.query(Booking).filter(
                Booking.status == "completed"
            ).count(),
            "cancelled": db.query(Booking).filter(
                Booking.status == "cancelled"
            ).count()
        }

    @staticmethod
    def get_rental_report(db: Session):
        return {
            "total_rentals": db.query(Rental).count(),
            "active": db.query(Rental).filter(
                Rental.status == "active"
            ).count(),
            "completed": db.query(Rental).filter(
                Rental.status == "completed"
            ).count()
        }

    @staticmethod
    def get_sales_report(db: Session):
        total_sales = db.query(
            func.coalesce(func.sum(SalesOrder.total_amount), 0)
        ).filter(
            SalesOrder.status == "completed"
        ).scalar()

        return {
            "total_orders": db.query(SalesOrder).count(),
            "completed_orders": db.query(SalesOrder).filter(
                SalesOrder.status == "completed"
            ).count(),
            "completed_sales_amount": float(total_sales)
        }

    @staticmethod
    def get_revenue_report(db: Session):
        total_revenue = db.query(
            func.coalesce(func.sum(Payment.amount), 0)
        ).filter(
            Payment.status == "success"
        ).scalar()

        successful_count = db.query(Payment).filter(
            Payment.status == "success"
        ).count()

        pending_count = db.query(Payment).filter(
            Payment.status == "pending"
        ).count()

        failed_count = db.query(Payment).filter(
            Payment.status == "failed"
        ).count()

        return {
            "total_collected_revenue": float(total_revenue),
            "successful_payments": successful_count,
            "pending_payments": pending_count,
            "failed_payments": failed_count
        }

    @staticmethod
    def get_monthly_revenue_report(db: Session):
        results = db.query(
            extract("year", Payment.paid_at).label("year"),
            extract("month", Payment.paid_at).label("month"),
            func.sum(Payment.amount).label("revenue")
        ).filter(
            Payment.status == "success",
            Payment.paid_at.isnot(None)
        ).group_by(
            extract("year", Payment.paid_at),
            extract("month", Payment.paid_at)
        ).order_by(
            extract("year", Payment.paid_at),
            extract("month", Payment.paid_at)
        ).all()

        return [
            {
                "year": int(row.year),
                "month": int(row.month),
                "revenue": float(row.revenue)
            }
            for row in results
        ]

    @staticmethod
    def get_invoice_report(db: Session):
        return {
            "total_invoices": db.query(Invoice).count(),
            "paid": db.query(Invoice).filter(
                Invoice.status == "paid"
            ).count(),
            "unpaid": db.query(Invoice).filter(
                Invoice.status == "unpaid"
            ).count()
        }

    @staticmethod
    def get_activity_report(db: Session):
        total_activities = db.query(AuditLog).count()

        recent_activities = db.query(AuditLog).order_by(
            AuditLog.created_at.desc()
        ).limit(10).all()

        return {
            "total_activities": total_activities,
            "recent_activities": [
                {
                    "id": activity.id,
                    "user_id": activity.user_id,
                    "action": activity.action,
                    "entity_type": activity.entity_type,
                    "entity_id": activity.entity_id,
                    "description": activity.description,
                    "created_at": activity.created_at
                }
                for activity in recent_activities
            ]
        }
