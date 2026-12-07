from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User


async def find_user_by_username(
    username: str,
    session: AsyncSession,
) -> User | None:
    return await session.scalar(select(User).where(User.username == username))


async def create_user_rep(user: User, session: AsyncSession) -> None:
    session.add(user)
