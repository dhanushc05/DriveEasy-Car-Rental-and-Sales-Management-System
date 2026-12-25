
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.schemas.notification import (
    NotificationCreate,
    NotificationUpdate,
    NotificationResponse
)
from app.services.notification_service import NotificationService


router = APIRouter()


@router.get("/health")
def notification_health():
    return {
        "status": "success",
        "module": "Notification Management"
    }


@router.post("/", response_model=NotificationResponse, status_code=201)
def create_notification(
    data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    try:
        return NotificationService.create_notification(db, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me", response_model=list[NotificationResponse])
def my_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return NotificationService.get_user_notifications(
        db, current_user.id
    )


@router.get("/", response_model=list[NotificationResponse])
def list_notifications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    return NotificationService.get_all(db, skip, limit)


@router.get("/{notification_id}", response_model=NotificationResponse)
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    notification = NotificationService.get_by_id(
        db, notification_id
    )

    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")

    if (
        current_user.role == "customer"
        and notification.user_id != current_user.id
    ):
        raise HTTPException(status_code=403, detail="Access denied")

    return notification


@router.patch("/{notification_id}/status", response_model=NotificationResponse)
def update_notification_status(
    notification_id: int,
    data: NotificationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff"))
):
    notification = NotificationService.get_by_id(
        db, notification_id
    )

    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")

    try:
        return NotificationService.update_status(
            db, notification, data.status
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    notification = NotificationService.get_by_id(
        db, notification_id
    )

    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")

    NotificationService.delete_notification(db, notification)

    return {
        "message": "Notification deleted successfully"
    }
