from datetime import datetime

from pydantic import BaseModel


class ScheduledPostResponse(BaseModel):
    id: str
    task_run_id: str
    platform: str
    content_type: str
    title: str
    body: str
    scheduled_for: datetime
    status: str
    metadata: dict


class DemoSendRequest(BaseModel):
    channel: str = "slack"
    message: str | None = None


class DemoInboxResponse(BaseModel):
    id: str
    channel: str
    title: str
    message: str
    payload: dict
    created_at: datetime
