from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select
from app.models import Room

async def get_rooms(session: AsyncSession) -> list[Room]:
    result = await session.scalars(select(Room))
    return list(result)