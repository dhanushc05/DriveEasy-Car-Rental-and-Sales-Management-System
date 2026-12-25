
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.reports_service import ReportsService

router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "module": "Reports"
    }


@router.get("/bookings")
def booking_report(db: Session = Depends(get_db)):
    return ReportsService.get_booking_report(db)


@router.get("/rentals")
def rental_report(db: Session = Depends(get_db)):
    return ReportsService.get_rental_report(db)


@router.get("/sales")
def sales_report(db: Session = Depends(get_db)):
    return ReportsService.get_sales_report(db)


@router.get("/revenue")
def revenue_report(db: Session = Depends(get_db)):
    return ReportsService.get_revenue_report(db)


@router.get("/monthly-revenue")
def monthly_revenue_report(db: Session = Depends(get_db)):
    return ReportsService.get_monthly_revenue_report(db)


@router.get("/invoices")
def invoice_report(db: Session = Depends(get_db)):
    return ReportsService.get_invoice_report(db)


@router.get("/activities")
def activity_report(db: Session = Depends(get_db)):
    return ReportsService.get_activity_report(db)
