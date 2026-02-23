from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import SessionLocal, get_db
from app.core.metrics import metrics_store
from app.models import AgentInstance, AgentSchedule, BillingUsage, TaskRun, User
from app.schemas.agents import (
    AgentCreateRequest,
    AgentPermissionsUpdateRequest,
    AgentResponse,
    TaskRunRequest,
    TaskRunResponse,
    BuildPlanRequest,
    CompileClawRequest,
)
from app.services.activity import activity_broker
from app.services.approvals import approval_service
from app.services.audit import audit_service
from app.services.billing import billing_service
from app.services.brand_voice_service import brand_voice_service
from app.services.plugin_registry import plugin_registry
from app.services.rate_limiter import rate_limiter
from app.services.runtime import runtime_service
from app.services.task_queue import task_queue_service
from app.services.llm_planner import planner_service
from app.services.claw_compiler import claw_compiler

router = APIRouter(prefix="/api/agents", tags=["agents"])
settings = get_settings()

def _to_agent_response(agent: AgentInstance) -> AgentResponse:
    return AgentResponse(
        id=agent.id,
        claw_slug=agent.claw_slug,
        name=agent.name,
        status=agent.status,
        dry_run=agent.dry_run,
        approval_mode=agent.approval_mode,
        kill_switch=agent.kill_switch,
        demo_mode=agent.demo_mode,
        permission_profile=agent.permission_profile,
        memory_profile=agent.memory_profile,
        budget_cap_usd=agent.budget_cap_usd,
        created_at=agent.created_at,
        updated_at=agent.updated_at,
    )

def _to_task_response(task: TaskRun) -> TaskRunResponse:
    return TaskRunResponse(
        id=task.id,
        agent_id=task.agent_id,
        task_type=task.task_type,
        status=task.status,
        requires_approval=task.requires_approval,
        approval_status=task.approval_status,
        started_at=task.started_at,
        ended_at=task.ended_at,
        output_payload=task.output_payload,
        error=task.error,
    )

def _execute_task(agent_id: str, task_id: str) -> None:
    db = SessionLocal()
    try:
        agent = db.scalar(select(AgentInstance).where(AgentInstance.id == agent_id))
        task = db.scalar(select(TaskRun).where(TaskRun.id == task_id))
        if not agent or not task:
            return

        plugin = plugin_registry.get_plugin(agent.claw_slug)
        runtime_service.run_task(db, agent, task, plugin)
        metrics_store.inc("task_runs_total")
        metrics_store.inc_daily("runs")
        if task.status == "failed":
            metrics_store.inc_daily("failures")

        if task.requires_approval and task.approval_status == "pending":
            approval_service.create_if_needed(
                db,
                task=task,
                action_type="publish_content",
                reason="Destructive action requested with approval mode enabled",
            )
        task_queue_service.dequeue(agent.id, task.id)
        agent.status = "idle"
        db.commit()
    finally:
        db.close()

@router.get("", response_model=list[AgentResponse])
def list_agents(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[AgentResponse]:
    agents = list(db.scalars(select(AgentInstance).where(AgentInstance.user_id == user.id)))
    return [_to_agent_response(agent) for agent in agents]

@router.post("/build-plan")
async def build_plan(
    body: BuildPlanRequest,
    user: User = Depends(get_current_user),
) -> dict:
    plan = await planner_service.create_plan(body.intent)
    return plan

@router.post("/compile-claw", response_model=AgentResponse)
def compile_claw(
    body: CompileClawRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentResponse:
    agent_create_request = claw_compiler.compile(body.plan)
    return create_agent(agent_create_request, db, user)

@router.post("", response_model=AgentResponse)
def create_agent(
    body: AgentCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentResponse:
    try:
        plugin = plugin_registry.get_plugin(body.claw_slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    budget_cap = body.budget_cap_usd or settings.default_budget_cap_usd

    agent = AgentInstance(
        user_id=user.id,
        claw_slug=plugin.slug,
        name=body.name,
        dry_run=body.dry_run,
        approval_mode=body.approval_mode,
        demo_mode=body.demo_mode,
        permission_profile=body.permission_profile.model_dump(),
        memory_profile=body.memory_profile,
        budget_cap_usd=budget_cap,
        status="idle",
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    brand_voice_service.get_or_create(db, agent)
    for idx, rrule in enumerate(plugin.default_schedules):
        db.add(
            AgentSchedule(
                agent_id=agent.id,
                rrule=rrule,
                timezone="UTC",
                active=True,
                next_run_at=datetime.now(timezone.utc) + timedelta(days=idx + 1),
            )
        )
    db.commit()

    audit_service.log(
        db,
        actor=user.external_id,
        action="agent.create",
        resource_type="agent",
        resource_id=agent.id,
        metadata={"claw_slug": agent.claw_slug},
    )
    return _to_agent_response(agent)


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return _to_agent_response(agent)


@router.patch("/{agent_id}/permissions", response_model=AgentResponse)
def update_agent_permissions(
    agent_id: str,
    body: AgentPermissionsUpdateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    if body.dry_run is not None:
        agent.dry_run = body.dry_run
    if body.approval_mode is not None:
        agent.approval_mode = body.approval_mode
    if body.kill_switch is not None:
        agent.kill_switch = body.kill_switch
    if body.demo_mode is not None:
        agent.demo_mode = body.demo_mode
    if body.permission_profile is not None:
        agent.permission_profile = body.permission_profile.model_dump()
    if body.budget_cap_usd is not None:
        agent.budget_cap_usd = body.budget_cap_usd

    db.commit()
    db.refresh(agent)
    audit_service.log(
        db,
        actor=user.external_id,
        action="agent.permissions.update",
        resource_type="agent",
        resource_id=agent.id,
        metadata={"dry_run": agent.dry_run, "approval_mode": agent.approval_mode},
    )
    return _to_agent_response(agent)


@router.post("/{agent_id}/kill", response_model=AgentResponse)
def kill_agent(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent.kill_switch = True
    agent.status = "killed"
    db.commit()
    db.refresh(agent)
    audit_service.log(
        db,
        actor=user.external_id,
        action="agent.kill_switch.enabled",
        resource_type="agent",
        resource_id=agent.id,
        metadata={"status": agent.status},
    )
    return _to_agent_response(agent)


@router.post("/{agent_id}/run", response_model=TaskRunResponse)
def run_agent_task(
    agent_id: str,
    body: TaskRunRequest,
    background_tasks: BackgroundTasks,
    sync: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TaskRunResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if agent.kill_switch:
        raise HTTPException(status_code=423, detail="Kill switch is enabled for this agent")
    if not rate_limiter.allow(f"{user.id}:{agent.id}"):
        raise HTTPException(status_code=429, detail="Run limit reached. Try again in a minute")

    estimated_units = max(len(str(body.payload)) / 1000, 1)
    projected_cost = estimated_units * 0.004
    existing_spend = db.scalar(
        select(func.coalesce(func.sum(BillingUsage.total_cost_usd), 0)).where(
            BillingUsage.user_id == user.id,
            BillingUsage.agent_id == agent.id,
        )
    )
    if float(existing_spend or 0) + projected_cost > agent.budget_cap_usd:
        raise HTTPException(status_code=402, detail="Budget cap exceeded for this run")
    billing_service.meter_usage(
        db,
        user_id=user.id,
        agent_id=agent.id,
        metric="llm_units",
        units=estimated_units,
        unit_cost_usd=0.004,
    )

    task = TaskRun(
        agent_id=agent.id,
        task_type=body.task_type,
        status="queued",
        input_payload=body.payload,
        approval_status="pending" if agent.approval_mode else "not_required",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    agent.status = "running"
    db.commit()

    task_queue_service.enqueue(agent.id, task.id)
    activity_broker.publish(agent.id, "run.queued", f"Queued task {task.task_type}", {"run_id": task.id})
    audit_service.log(
        db,
        actor=user.external_id,
        action="task.run",
        resource_type="task_run",
        resource_id=task.id,
        metadata={"task_type": body.task_type},
    )

    # We removed the synchronous override (sync=True).
    # Real AI agents and wrappers must run via background queues
    # so they do not block the active HTTP request.
    background_tasks.add_task(_execute_task, agent.id, task.id)

    return _to_task_response(task)


@router.get("/{agent_id}/runs/{run_id}", response_model=TaskRunResponse)
def get_task_run(
    agent_id: str,
    run_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TaskRunResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    task = db.scalar(select(TaskRun).where(TaskRun.id == run_id, TaskRun.agent_id == agent.id))
    if not task:
        raise HTTPException(status_code=404, detail="Task run not found")

    if task.status in {"completed", "failed"}:
        agent.status = "idle"
        agent.updated_at = datetime.utcnow()
        db.commit()

    return _to_task_response(task)


@router.get("/{agent_id}/runs", response_model=list[TaskRunResponse])
def list_runs(
    agent_id: str,
    limit: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[TaskRunResponse]:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    runs = list(
        db.scalars(
            select(TaskRun)
            .where(TaskRun.agent_id == agent.id)
            .order_by(
                TaskRun.started_at.desc().nullslast(),
                TaskRun.ended_at.desc().nullslast(),
                TaskRun.id.desc(),
            )
            .limit(limit)
        )
    )
    return [_to_task_response(run) for run in runs]


@router.get("/{agent_id}/schedules")
def list_schedules(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[dict]:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    schedules = list(db.scalars(select(AgentSchedule).where(AgentSchedule.agent_id == agent.id)))
    return [
        {
            "id": schedule.id,
            "rrule": schedule.rrule,
            "timezone": schedule.timezone,
            "active": schedule.active,
            "next_run_at": schedule.next_run_at,
        }
        for schedule in schedules
    ]
