from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ActivityEvent(BaseModel):
    topic: str
    message: str
    level: str = "info"
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
