from sqlalchemy.orm import Session

from app.models import AuditLog


class AuditService:
    def log(
        self,
        db: Session,
        actor: str,
        action: str,
        resource_type: str,
        resource_id: str,
        metadata: dict | None = None,
    ) -> None:
        db.add(
            AuditLog(
                actor=actor,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                metadata_json=metadata or {},
            )
        )
        db.commit()


audit_service = AuditService()
