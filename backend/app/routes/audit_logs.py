
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.audit_log import AuditLog
from app.services.audit_log_service import AuditLogService
from app.dependencies.auth import require_roles

router = APIRouter()


@router.get("/health")
def route_health():
    return {
        "status": "success",
        "module": "Audit Logs"
    }


@router.get("/")
def get_audit_logs(
    user_id: int = None,
    action: str = None,
    entity_type: str = None,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    logs = AuditLogService.get_logs(
        db=db,
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        limit=limit
    )

    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "old_values": log.old_values,
            "new_values": log.new_values,
            "ip_address": log.ip_address,
            "description": log.description,
            "created_at": log.created_at
        }
        for log in logs
    ]


@router.post("/")
def create_audit_log(
    request: Request,
    user_id: int = None,
    action: str = "CREATE",
    entity_type: str = "Car",
    entity_id: int = None,
    description: str = "Test audit log",
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    log = AuditLogService.create_log(
        db=db,
        user_id=current_user.id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=request.client.host if request.client else None,
        description=description
    )

    return {
        "message": "Audit log created successfully",
        "id": log.id,
        "action": log.action,
        "entity_type": log.entity_type
    }
