from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.metrics import metrics_store

router = APIRouter(prefix="", tags=["health"])


@router.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@router.get("/readyz")
def readyz(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.get("/metrics")
def metrics() -> dict:
    return {
        "summary": metrics_store.summary(),
        "counters": metrics_store.snapshot(),
    }
