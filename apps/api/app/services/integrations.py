from sqlalchemy.orm import Session

from app.models import IntegrationConnection


class IntegrationService:
    def connect(
        self,
        db: Session,
        user_id: str,
        provider: str,
        scopes: list[str],
        secret_ref: str | None = None,
    ) -> IntegrationConnection:
        integration = IntegrationConnection(
            user_id=user_id,
            provider=provider,
            status="connected_stub",
            scopes=scopes,
            secret_ref=secret_ref,
        )
        db.add(integration)
        db.commit()
        db.refresh(integration)
        return integration


integration_service = IntegrationService()
