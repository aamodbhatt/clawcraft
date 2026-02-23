from pydantic import BaseModel


class Plan(BaseModel):
    id: str
    name: str
    monthly_price_usd: float
    included_llm_credits: float
    seats: int


class CheckoutRequest(BaseModel):
    plan_id: str
    success_url: str
    cancel_url: str
