from datetime import datetime

from pydantic import BaseModel


class ApprovalResponse(BaseModel):
    id: str
    task_run_id: str
    action_type: str
    reason: str
    status: str
    requested_at: datetime
    resolved_at: datetime | None


class ApprovalDecisionRequest(BaseModel):
    approve: bool
