
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "module": "Dashboard"
    }


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db)
):
    return DashboardService.get_summary(db)
