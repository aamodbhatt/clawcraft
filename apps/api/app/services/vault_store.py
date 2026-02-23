from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SecretEntry
from app.services.secrets_vault import secrets_vault


class VaultStoreService:
    def store(self, db: Session, user_id: str, key_name: str, secret_value: str) -> SecretEntry:
        ciphertext = secrets_vault.encrypt(secret_value)
        ref = secrets_vault.make_ref(user_id=user_id, key_name=key_name)
        entry = SecretEntry(user_id=user_id, key_name=key_name, ciphertext=ciphertext, ref=ref)
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    def list(self, db: Session, user_id: str) -> list[SecretEntry]:
        return list(db.scalars(select(SecretEntry).where(SecretEntry.user_id == user_id).order_by(SecretEntry.created_at.desc())))


vault_store_service = VaultStoreService()
