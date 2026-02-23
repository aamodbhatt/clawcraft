from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.approvals import ApprovalDecisionRequest, ApprovalResponse
from app.services.approvals import approval_service
from app.services.audit import audit_service

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalResponse])
def list_pending_approvals(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ApprovalResponse]:
    approvals = approval_service.list_pending(db)
    return [
        ApprovalResponse(
            id=item.id,
            task_run_id=item.task_run_id,
            action_type=item.action_type,
            reason=item.reason,
            status=item.status,
            requested_at=item.requested_at,
            resolved_at=item.resolved_at,
        )
        for item in approvals
    ]


@router.post("/{approval_id}", response_model=ApprovalResponse)
def resolve_approval(
    approval_id: str,
    body: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApprovalResponse:
    approval = approval_service.resolve(db, approval_id, resolver_id=user.external_id, approve=body.approve)
    audit_service.log(
        db,
        actor=user.external_id,
        action="approval.resolve",
        resource_type="approval",
        resource_id=approval.id,
        metadata={"status": approval.status},
    )

    return ApprovalResponse(
        id=approval.id,
        task_run_id=approval.task_run_id,
        action_type=approval.action_type,
        reason=approval.reason,
        status=approval.status,
        requested_at=approval.requested_at,
        resolved_at=approval.resolved_at,
    )
