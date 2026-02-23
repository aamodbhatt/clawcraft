from pydantic import BaseModel, Field


class IntegrationConnectRequest(BaseModel):
    provider: str
    scopes: list[str] = Field(default_factory=list)
    secret_value: str | None = None


class IntegrationResponse(BaseModel):
    id: str
    provider: str
    status: str
    scopes: list[str]
