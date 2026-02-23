from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ApprovalRequest, TaskRun


class ApprovalService:
    def create_if_needed(self, db: Session, task: TaskRun, action_type: str, reason: str) -> ApprovalRequest:
        approval = ApprovalRequest(task_run_id=task.id, action_type=action_type, reason=reason, status="pending")
        db.add(approval)
        db.commit()
        db.refresh(approval)
        return approval

    def list_pending(self, db: Session) -> list[ApprovalRequest]:
        return list(db.scalars(select(ApprovalRequest).where(ApprovalRequest.status == "pending")))

    def resolve(self, db: Session, approval_id: str, resolver_id: str, approve: bool) -> ApprovalRequest:
        approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.id == approval_id))
        if not approval:
            raise HTTPException(status_code=404, detail="Approval request not found")

        approval.status = "approved" if approve else "rejected"
        approval.resolved_at = datetime.utcnow()
        approval.resolver_id = resolver_id

        task = db.scalar(select(TaskRun).where(TaskRun.id == approval.task_run_id))
        if task and task.approval_status == "pending":
            task.approval_status = approval.status

        db.commit()
        db.refresh(approval)
        return approval


approval_service = ApprovalService()
