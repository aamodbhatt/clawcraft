from dataclasses import dataclass

from fastapi import Header, HTTPException, status


@dataclass
class AuthenticatedUser:
    external_id: str


async def get_authenticated_user(x_user_id: str | None = Header(default=None)) -> AuthenticatedUser:
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return AuthenticatedUser(external_id=x_user_id)
