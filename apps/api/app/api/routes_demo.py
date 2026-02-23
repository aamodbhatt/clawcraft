from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import SessionLocal, get_db
from app.core.metrics import metrics_store
from app.models import AgentInstance, AgentSchedule, TaskRun, User
from app.schemas.demo import DemoTryRequest
from app.services.audit import audit_service
from app.services.brand_voice_service import brand_voice_service
from app.services.plugin_registry import plugin_registry
from app.services.runtime import runtime_service
from app.services.activity import activity_broker

router = APIRouter(prefix="/api/demo", tags=["demo"])

def _execute_demo_task(agent_id: str, task_id: str) -> None:
    db = SessionLocal()
    try:
        agent = db.scalar(select(AgentInstance).where(AgentInstance.id == agent_id))
        task = db.scalar(select(TaskRun).where(TaskRun.id == task_id))
        if not agent or not task:
            return

        plugin = plugin_registry.get_plugin("content-ops")
        runtime_service.run_task(db, agent, task, plugin)
        agent.status = "idle"
        db.commit()

        metrics_store.inc("task_runs_total")
        metrics_store.inc_daily("runs")
        if task.status == "failed":
            metrics_store.inc_daily("failures")
    finally:
        db.close()


@router.post("/try")
def try_demo(
    body: DemoTryRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    plugin = plugin_registry.get_plugin("content-ops")

    agent = db.scalar(
        select(AgentInstance).where(
            AgentInstance.user_id == user.id,
            AgentInstance.claw_slug == "content-ops",
            AgentInstance.demo_mode.is_(True),
        )
    )

    if not agent:
        agent = AgentInstance(
            user_id=user.id,
            claw_slug="content-ops",
            name="Content Ops Demo",
            status="idle",
            dry_run=True,
            approval_mode=True,
            demo_mode=True,
            permission_profile=plugin.permission_profile.model_dump(),
            memory_profile={"brand_voice": "Direct and useful"},
            budget_cap_usd=150,
        )
        db.add(agent)
        db.commit()
        db.refresh(agent)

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

    brand_voice_service.get_or_create(db, agent)

    task = TaskRun(
        agent_id=agent.id,
        task_type="generate-week",
        status="queued",
        input_payload={
            "demo_mode": True,
            "niche": body.niche,
            "report_channel": body.report_channel,
            "send_summary": True,
        },
        approval_status="pending" if agent.approval_mode else "not_required",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    agent.status = "running"
    db.commit()

    activity_broker.publish(agent.id, "run.queued", "Queued demo weekly generation run", {"run_id": task.id})
    background_tasks.add_task(_execute_demo_task, agent.id, task.id)

    return {
        "agent": {
            "id": agent.id,
            "name": agent.name,
            "status": "running",
            "demo_mode": agent.demo_mode,
        },
        "run": {
            "id": task.id,
            "task_type": task.task_type,
            "status": task.status,
            "summary": "Generating weekly content plan...",
        },
    }
