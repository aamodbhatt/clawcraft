from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import BillingUsage, User
from app.schemas.billing import CheckoutRequest, Plan
from app.services.billing import billing_service

router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.get("/plans", response_model=list[Plan])
def plans() -> list[Plan]:
    return [Plan(**plan.__dict__) for plan in billing_service.list_plans()]


@router.post("/checkout")
def create_checkout_session(
    body: CheckoutRequest,
    _: User = Depends(get_current_user),
) -> dict:
    url = billing_service.create_checkout_session(
        plan_id=body.plan_id,
        success_url=body.success_url,
        cancel_url=body.cancel_url,
    )
    return {"checkout_url": url}


@router.get("/usage")
def usage_summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    total = db.scalar(
        select(func.coalesce(func.sum(BillingUsage.total_cost_usd), 0)).where(BillingUsage.user_id == user.id)
    )
    by_metric = db.execute(
        select(BillingUsage.metric, func.sum(BillingUsage.total_cost_usd)).where(BillingUsage.user_id == user.id).group_by(BillingUsage.metric)
    ).all()
    return {
        "total_cost_usd": float(total or 0),
        "by_metric": [{"metric": item[0], "cost_usd": float(item[1] or 0)} for item in by_metric],
    }
