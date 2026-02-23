from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.secrets import SecretCreateRequest, SecretResponse
from app.services.audit import audit_service
from app.services.vault_store import vault_store_service

router = APIRouter(prefix="/api/secrets", tags=["secrets"])


@router.post("", response_model=SecretResponse)
def create_secret(
    body: SecretCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SecretResponse:
    entry = vault_store_service.store(db, user_id=user.id, key_name=body.key_name, secret_value=body.secret_value)
    audit_service.log(
        db,
        actor=user.external_id,
        action="secret.create",
        resource_type="secret",
        resource_id=entry.id,
        metadata={"key_name": body.key_name, "ref": entry.ref},
    )
    return SecretResponse(id=entry.id, key_name=entry.key_name, ref=entry.ref, created_at=entry.created_at)


@router.get("", response_model=list[SecretResponse])
def list_secrets(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[SecretResponse]:
    entries = vault_store_service.list(db, user_id=user.id)
    return [SecretResponse(id=e.id, key_name=e.key_name, ref=e.ref, created_at=e.created_at) for e in entries]
