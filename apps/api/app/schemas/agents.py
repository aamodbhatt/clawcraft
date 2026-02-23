from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.plugins import ClawPermissionProfile


class AgentCreateRequest(BaseModel):
    claw_slug: str
    name: str
    dry_run: bool = True
    approval_mode: bool = True
    demo_mode: bool = True
    permission_profile: ClawPermissionProfile = Field(default_factory=ClawPermissionProfile)
    memory_profile: dict[str, Any] = Field(default_factory=dict)
    budget_cap_usd: float | None = None


class AgentResponse(BaseModel):
    id: str
    claw_slug: str
    name: str
    status: str
    dry_run: bool
    approval_mode: bool
    kill_switch: bool
    demo_mode: bool
    permission_profile: dict[str, Any]
    memory_profile: dict[str, Any]
    budget_cap_usd: float
    created_at: datetime
    updated_at: datetime


class AgentPermissionsUpdateRequest(BaseModel):
    dry_run: bool | None = None
    approval_mode: bool | None = None
    kill_switch: bool | None = None
    demo_mode: bool | None = None
    permission_profile: ClawPermissionProfile | None = None
    budget_cap_usd: float | None = None


class TaskRunRequest(BaseModel):
    task_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class TaskRunResponse(BaseModel):
    id: str
    agent_id: str
    task_type: str
    status: str
    requires_approval: bool
    approval_status: str
    started_at: datetime | None
    ended_at: datetime | None
    output_payload: dict[str, Any]
    error: str | None
