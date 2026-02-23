from dataclasses import dataclass

import stripe
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import BillingUsage


@dataclass(frozen=True)
class PlanConfig:
    id: str
    name: str
    monthly_price_usd: float
    included_llm_credits: float
    seats: int


PLANS = [
    PlanConfig(id="solo", name="Solo", monthly_price_usd=49, included_llm_credits=80, seats=1),
    PlanConfig(id="pro", name="Pro", monthly_price_usd=149, included_llm_credits=320, seats=3),
    PlanConfig(id="agency", name="Agency", monthly_price_usd=499, included_llm_credits=1200, seats=10),
]


class BillingService:
    def __init__(self) -> None:
        self.settings = get_settings()
        if self.settings.stripe_secret_key:
            stripe.api_key = self.settings.stripe_secret_key

    def list_plans(self) -> list[PlanConfig]:
        return PLANS

    def meter_usage(
        self,
        db: Session,
        user_id: str,
        agent_id: str,
        metric: str,
        units: float,
        unit_cost_usd: float,
    ) -> BillingUsage:
        usage = BillingUsage(
            user_id=user_id,
            agent_id=agent_id,
            metric=metric,
            units=units,
            unit_cost_usd=unit_cost_usd,
            total_cost_usd=round(units * unit_cost_usd, 6),
        )
        db.add(usage)
        db.commit()
        db.refresh(usage)
        return usage

    def create_checkout_session(self, plan_id: str, success_url: str, cancel_url: str) -> str:
        if not self.settings.stripe_secret_key:
            raise HTTPException(status_code=503, detail="Stripe is not configured")

        plan = next((p for p in PLANS if p.id == plan_id), None)
        if not plan:
            raise HTTPException(status_code=404, detail="Unknown plan")

        session = stripe.checkout.Session.create(
            mode="subscription",
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "recurring": {"interval": "month"},
                        "product_data": {"name": f"Clawcraft {plan.name}"},
                        "unit_amount": int(plan.monthly_price_usd * 100),
                    },
                    "quantity": 1,
                }
            ],
            success_url=success_url,
            cancel_url=cancel_url,
        )
        return session.url


billing_service = BillingService()
