from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import AuditLog, TaskRun, User

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("/logs")
def list_audit_logs(
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[dict]:
    logs = list(db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)))
    return [
        {
            "id": log.id,
            "actor": log.actor,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "metadata": log.metadata_json,
            "created_at": log.created_at,
        }
        for log in logs
    ]


@router.get("/replay/{run_id}")
def replay_run(
    run_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> dict:
    task = db.scalar(select(TaskRun).where(TaskRun.id == run_id))
    if not task:
        raise HTTPException(status_code=404, detail="Task run not found")

    return {
        "run_id": task.id,
        "task_type": task.task_type,
        "status": task.status,
        "started_at": task.started_at,
        "ended_at": task.ended_at,
        "input": task.input_payload,
        "output": task.output_payload,
        "error": task.error,
    }
