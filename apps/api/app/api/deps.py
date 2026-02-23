from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import AuthenticatedUser, get_authenticated_user
from app.models import User
from app.services.user_service import get_or_create_user


def get_current_user(
    db: Session = Depends(get_db),
    auth_user: AuthenticatedUser = Depends(get_authenticated_user),
) -> User:
    return get_or_create_user(db, external_id=auth_user.external_id)
