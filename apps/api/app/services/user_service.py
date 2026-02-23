from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


def get_or_create_user(db: Session, external_id: str) -> User:
    user = db.scalar(select(User).where(User.external_id == external_id))
    if user:
        return user
    user = User(external_id=external_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
