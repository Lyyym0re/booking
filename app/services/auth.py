import os
from datetime import UTC, datetime, timedelta

import jwt
from fastapi.concurrency import run_in_threadpool
from psycopg.errors import UniqueViolation
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.repositories import auth as auth_repository


class WrongUsernameOrPassword(Exception):
    pass


class UserNameIsTaken(Exception):
    pass


async def authenticate_user(
    username: str,
    password: str,
    session: AsyncSession,
) -> User:
    user = await auth_repository.find_user_by_username(username, session)
    if user is None:
        raise WrongUsernameOrPassword
    passwords = PasswordHash.recommended()
    valid = await run_in_threadpool(
        passwords.verify,
        password,
        user.password_hash,
    )
    if not valid:
        raise WrongUsernameOrPassword
    return user


def create_access_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(UTC) + timedelta(minutes=15),
    }
    return jwt.encode(payload, os.environ["JWT_SECRET_KEY"], algorithm="HS256")


async def create_user(
    username: str,
    password: str,
    session: AsyncSession,
) -> User:
    passwords = PasswordHash.recommended()
    password_hash = await run_in_threadpool(passwords.hash, password)
    user = User(username=username, password_hash=password_hash)
    await auth_repository.create_user_rep(user, session)
    try:
        await session.commit()
    except IntegrityError as err:
        await session.rollback()

        if (
            isinstance(err.orig, UniqueViolation)
            and err.orig.diag.constraint_name == "uq_users_username"
        ):
            raise UserNameIsTaken
        raise

    await session.refresh(user)
    return user
