from datetime import datetime

from pydantic import BaseModel


class APIMessage(BaseModel):
    message: str


class Timestamped(BaseModel):
    created_at: datetime
