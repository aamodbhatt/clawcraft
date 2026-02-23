from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.integrations import IntegrationConnectRequest, IntegrationResponse
from app.services.audit import audit_service
from app.services.integrations import integration_service
from app.services.vault_store import vault_store_service

router = APIRouter(prefix="/api/integrations", tags=["integrations"])


@router.post("/connect", response_model=IntegrationResponse)
def connect_integration(
    body: IntegrationConnectRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> IntegrationResponse:
    secret_ref = None
    if body.secret_value:
        secret = vault_store_service.store(
            db,
            user_id=user.id,
            key_name=f"{body.provider}_token",
            secret_value=body.secret_value,
        )
        secret_ref = secret.ref

    integration = integration_service.connect(
        db,
        user.id,
        provider=body.provider,
        scopes=body.scopes,
        secret_ref=secret_ref,
    )
    audit_service.log(
        db,
        actor=user.external_id,
        action="integration.connect",
        resource_type="integration",
        resource_id=integration.id,
        metadata={"provider": body.provider, "scopes": body.scopes, "secret_ref": secret_ref},
    )

    return IntegrationResponse(
        id=integration.id,
        provider=integration.provider,
        status=integration.status,
        scopes=integration.scopes,
    )
