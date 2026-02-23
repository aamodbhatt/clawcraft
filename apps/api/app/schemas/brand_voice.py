from datetime import datetime

from pydantic import BaseModel, Field


class BrandVoiceProfileRequest(BaseModel):
    preset: str = "balanced"
    tone: float = 0.55
    energy: float = 0.6
    formality: float = 0.45
    humor: float = 0.25
    example_phrases: list[str] = Field(default_factory=list)


class BrandVoiceProfileResponse(BaseModel):
    id: str
    agent_id: str
    preset: str
    tone: float
    energy: float
    formality: float
    humor: float
    example_phrases: list[str]
    updated_at: datetime
    created_at: datetime
