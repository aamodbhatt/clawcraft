from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AgentInstance, BrandVoiceProfile

DEFAULT_VOICE = {
    "preset": "balanced",
    "tone": 0.55,
    "energy": 0.6,
    "formality": 0.45,
    "humor": 0.25,
    "example_phrases": [
        "Ship this before overthinking it",
        "Steal this workflow and make it yours",
    ],
}


class BrandVoiceService:
    def get_or_create(self, db: Session, agent: AgentInstance) -> BrandVoiceProfile:
        profile = db.scalar(select(BrandVoiceProfile).where(BrandVoiceProfile.agent_id == agent.id))
        if profile:
            return profile

        memory_voice = agent.memory_profile.get("brand_voice") if isinstance(agent.memory_profile, dict) else None
        profile = BrandVoiceProfile(
            agent_id=agent.id,
            preset=DEFAULT_VOICE["preset"],
            tone=DEFAULT_VOICE["tone"],
            energy=DEFAULT_VOICE["energy"],
            formality=DEFAULT_VOICE["formality"],
            humor=DEFAULT_VOICE["humor"],
            example_phrases=[memory_voice] if isinstance(memory_voice, str) and memory_voice else DEFAULT_VOICE["example_phrases"],
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    def update(self, db: Session, profile: BrandVoiceProfile, payload: dict) -> BrandVoiceProfile:
        for key in ["preset", "tone", "energy", "formality", "humor", "example_phrases"]:
            if key in payload and payload[key] is not None:
                setattr(profile, key, payload[key])
        db.commit()
        db.refresh(profile)
        return profile


brand_voice_service = BrandVoiceService()
