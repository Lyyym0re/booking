from psycopg.errors import UniqueViolation
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.auth import get_user_object, create_user_rep
from pwdlib import PasswordHash
from fastapi.concurrency import run_in_threadpool
from app.models import User
from sqlalchemy.exc import IntegrityError


class WrongUsernameOrPassword(Exception):
    pass


class UserNameIsTaken(Exception):
    pass


async def check_correct_user(username: str, password: str, session: AsyncSession) -> User:
    user = await get_user_object(username, session)
    if user is None:
        raise WrongUsernameOrPassword
    passwords = PasswordHash.recommended()
    valid = await run_in_threadpool(passwords.verify, password, user.password_hash)
    if not valid:
        raise WrongUsernameOrPassword
    return user


async def create_user(username: str, password: str, session: AsyncSession) -> User:
    passwords = PasswordHash.recommended()
    password_hash = await run_in_threadpool(passwords.hash, password)
    user = User(username=username, password_hash=password_hash)
    await create_user_rep(user, session)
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
