from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import AgentInstance, TaskRun, User
from app.schemas.scheduling import DemoInboxResponse, DemoSendRequest
from app.services.activity import activity_broker
from app.services.audit import audit_service
from app.services.demo_inbox_service import demo_inbox_service

router = APIRouter(prefix="/api/inbox", tags=["demo-inbox"])


@router.get("/{agent_id}", response_model=list[DemoInboxResponse])
def list_demo_inbox(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[DemoInboxResponse]:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    items = demo_inbox_service.list_messages(db, agent_id=agent.id)
    return [
        DemoInboxResponse(
            id=item.id,
            channel=item.channel,
            title=item.title,
            message=item.message,
            payload=item.payload_json,
            created_at=item.created_at,
        )
        for item in items
    ]


@router.post("/{agent_id}/send-demo", response_model=DemoInboxResponse)
def send_demo_message(
    agent_id: str,
    body: DemoSendRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DemoInboxResponse:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    latest_run = db.scalar(
        select(TaskRun)
        .where(TaskRun.agent_id == agent.id, TaskRun.status == "completed")
        .order_by(
            TaskRun.ended_at.desc().nullslast(),
            TaskRun.started_at.desc().nullslast(),
            TaskRun.id.desc(),
        )
    )
    fallback = "Weekly content summary delivered in demo mode."
    latest_summary = (
        (latest_run.output_payload or {}).get("weekly_summary_message")
        if latest_run
        else None
    )
    message = body.message or latest_summary or fallback

    item = demo_inbox_service.add_message(
        db,
        user_id=user.id,
        agent_id=agent.id,
        channel=body.channel,
        title="Manual Demo Delivery",
        message=message,
        payload={"manual": True},
    )
    activity_broker.publish(agent.id, "content.delivery.manual", f"Sent demo summary to {body.channel.title()}")
    audit_service.log(
        db,
        actor=user.external_id,
        action="demo_inbox.send",
        resource_type="demo_inbox",
        resource_id=item.id,
        metadata={"channel": body.channel},
    )

    return DemoInboxResponse(
        id=item.id,
        channel=item.channel,
        title=item.title,
        message=item.message,
        payload=item.payload_json,
        created_at=item.created_at,
    )
