from pydantic import BaseModel


class DemoTryRequest(BaseModel):
    niche: str = "creator economy"
    report_channel: str = "slack"
