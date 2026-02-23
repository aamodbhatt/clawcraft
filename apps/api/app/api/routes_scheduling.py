from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import AgentInstance, User
from app.schemas.scheduling import ScheduledPostResponse
from app.services.scheduler_service import scheduler_service

router = APIRouter(prefix="/api/scheduled-posts", tags=["scheduled-posts"])


@router.get("/{agent_id}", response_model=list[ScheduledPostResponse])
def list_scheduled_posts(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[ScheduledPostResponse]:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    posts = scheduler_service.list_posts(db, agent_id=agent.id)
    return [
        ScheduledPostResponse(
            id=post.id,
            task_run_id=post.task_run_id,
            platform=post.platform,
            content_type=post.content_type,
            title=post.title,
            body=post.body,
            scheduled_for=post.scheduled_for,
            status=post.status,
            metadata=post.metadata_json,
        )
        for post in posts
    ]
