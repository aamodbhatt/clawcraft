from datetime import datetime

from pydantic import BaseModel


class SecretCreateRequest(BaseModel):
    key_name: str
    secret_value: str


class SecretResponse(BaseModel):
    id: str
    key_name: str
    ref: str
    created_at: datetime
