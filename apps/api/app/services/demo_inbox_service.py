from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DemoInboxMessage


class DemoInboxService:
    def add_message(
        self,
        db: Session,
        *,
        user_id: str,
        agent_id: str,
        channel: str,
        title: str,
        message: str,
        payload: dict | None = None,
    ) -> DemoInboxMessage:
        item = DemoInboxMessage(
            user_id=user_id,
            agent_id=agent_id,
            channel=channel,
            title=title,
            message=message,
            payload_json=payload or {},
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def list_messages(db: Session, agent_id: str, limit: int = 50) -> list[DemoInboxMessage]:
        return list(
            db.scalars(
                select(DemoInboxMessage)
                .where(DemoInboxMessage.agent_id == agent_id)
                .order_by(DemoInboxMessage.created_at.desc())
                .limit(limit)
            )
        )


demo_inbox_service = DemoInboxService()
