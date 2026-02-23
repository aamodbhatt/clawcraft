from typing import Any

from pydantic import BaseModel, Field


class ClawPermissionProfile(BaseModel):
    browser: bool = False
    filesystem: bool = False
    email: bool = False
    terminal: bool = False
    apis: bool = False


class ClawConfig(BaseModel):
    slug: str
    name: str
    version: str
    tagline: str
    market: str
    system_prompt: str
    permission_profile: ClawPermissionProfile
    memory_schema: dict[str, Any] = Field(default_factory=dict)
    default_schedules: list[str] = Field(default_factory=list)
    ui: dict[str, Any] = Field(default_factory=dict)
    workflows: list[dict[str, Any]] = Field(default_factory=list)
