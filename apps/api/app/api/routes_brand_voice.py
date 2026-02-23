from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import AgentInstance, User
from app.schemas.brand_voice import BrandVoiceProfileRequest, BrandVoiceProfileResponse
from app.services.audit import audit_service
from app.services.brand_voice_service import brand_voice_service

router = APIRouter(prefix="/api/brand-voice", tags=["brand-voice"])


def _ensure_agent(db: Session, user: User, agent_id: str) -> AgentInstance:
    agent = db.scalar(
        select(AgentInstance).where(AgentInstance.id == agent_id, AgentInstance.user_id == user.id)
    )
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


def _to_response(profile) -> BrandVoiceProfileResponse:
    return BrandVoiceProfileResponse(
        id=profile.id,
        agent_id=profile.agent_id,
        preset=profile.preset,
        tone=profile.tone,
        energy=profile.energy,
        formality=profile.formality,
        humor=profile.humor,
        example_phrases=profile.example_phrases,
        updated_at=profile.updated_at,
        created_at=profile.created_at,
    )


@router.get("/{agent_id}", response_model=BrandVoiceProfileResponse)
def get_brand_voice(
    agent_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> BrandVoiceProfileResponse:
    agent = _ensure_agent(db, user, agent_id)
    profile = brand_voice_service.get_or_create(db, agent)
    return _to_response(profile)


@router.put("/{agent_id}", response_model=BrandVoiceProfileResponse)
def update_brand_voice(
    agent_id: str,
    body: BrandVoiceProfileRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> BrandVoiceProfileResponse:
    agent = _ensure_agent(db, user, agent_id)
    profile = brand_voice_service.get_or_create(db, agent)
    profile = brand_voice_service.update(db, profile, body.model_dump())
    audit_service.log(
        db,
        actor=user.external_id,
        action="brand_voice.update",
        resource_type="brand_voice",
        resource_id=profile.id,
        metadata={"preset": profile.preset},
    )
    return _to_response(profile)
