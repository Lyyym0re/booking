import os
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.models import User

bearer = HTTPBearer()


class WrongUserID(Exception):
    pass


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> User:
    try:
        jwt_str = credentials.credentials
        payload = jwt.decode(
            jwt_str,
            os.environ["JWT_SECRET_KEY"],
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]}
        )
        user_id = int(payload["sub"])
    except (jwt.exceptions.InvalidTokenError, ValueError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401)
    return user


async def require_admin(
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    if user.role != "admin":
        raise HTTPException(status_code=403)
    return
