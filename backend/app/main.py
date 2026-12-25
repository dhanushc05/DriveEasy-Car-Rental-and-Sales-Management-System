
from fastapi import FastAPI, HTTPException 
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


from app.database import engine

app = FastAPI(
    title="DriveEasy",
    description="Car Rental and Sales Management System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to DriveEasy Car Rental and Sales Management System"
    }


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "database": "driveeasy_db",
            "message": "MySQL connection successful"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check your MySQL configuration."
        )


# DRIVE EASY ROUTES
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.branches import router as branches_router
from app.routes.customers import router as customers_router
from app.routes.staff import router as staff_router
from app.routes.cars import router as cars_router
from app.routes.bookings import router as bookings_router
from app.routes.rentals import router as rentals_router
from app.routes.inspections import router as inspections_router
from app.routes.damages import router as damages_router
from app.routes.maintenance import router as maintenance_router
from app.routes.sales import router as sales_router
from app.routes.payments import router as payments_router
from app.routes.invoices import router as invoices_router
from app.routes.coupons import router as coupons_router
from app.routes.reviews import router as reviews_router
from app.routes.pricing import router as pricing_router
from app.routes.notifications import router as notifications_router
from app.routes.comparisons import router as comparisons_router
from app.routes.recommendations import router as recommendations_router
from app.routes.dashboard import router as dashboard_router
from app.routes.reports import router as reports_router
from app.routes.audit_logs import router as audit_logs_router

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(branches_router, prefix="/branches", tags=["Branches"])
app.include_router(customers_router, prefix="/customers", tags=["Customers"])
app.include_router(staff_router, prefix="/staff", tags=["Staff"])
app.include_router(cars_router, prefix="/cars", tags=["Cars"])
app.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])
app.include_router(rentals_router, prefix="/rentals", tags=["Rentals"])
app.include_router(inspections_router, prefix="/inspections", tags=["Inspections"])
app.include_router(damages_router, prefix="/damages", tags=["Damages"])
app.include_router(maintenance_router, prefix="/maintenance", tags=["Maintenance"])
app.include_router(sales_router, prefix="/sales", tags=["Sales"])
app.include_router(payments_router, prefix="/payments", tags=["Payments"])
app.include_router(invoices_router, prefix="/invoices", tags=["Invoices"])
app.include_router(coupons_router, prefix="/coupons", tags=["Coupons"])
app.include_router(reviews_router, prefix="/reviews", tags=["Reviews"])
app.include_router(pricing_router, prefix="/pricing", tags=["Pricing"])
app.include_router(notifications_router, prefix="/notifications", tags=["Notifications"])
app.include_router(comparisons_router, prefix="/comparisons", tags=["Comparisons"])
app.include_router(recommendations_router, prefix="/recommendations", tags=["Recommendations"])
app.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(reports_router, prefix="/reports", tags=["Reports"])
app.include_router(audit_logs_router, prefix="/audit-logs", tags=["Audit Logs"])
