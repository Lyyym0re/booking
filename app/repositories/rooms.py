from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Room, Slots
from datetime import datetime

async def get_rooms(session: AsyncSession) -> list[Room]:
    result = await session.scalars(select(Room))
    return list(result)

async def find_room(room_id: int, session: AsyncSession) -> Room | None:
    return await session.get(Room, room_id)

async def get_slots_for_room(room_id: int, session: AsyncSession) -> list[Slots]:
    result = await session.scalars(select(Slots).where(Slots.room_id == room_id))
    return list(result)

async def create_room_rep(name: str, capacity: int | None, session: AsyncSession) -> Room:
    room = Room(name=name, capacity=capacity)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room

async def create_slots_rep(
        room_id: int,
        starts_at: datetime,
        ends_at: datetime,
        session: AsyncSession
) -> Slots:
    slot = Slots(room_id=room_id, starts_at=starts_at, ends_at=ends_at)
    session.add(slot)
    await session.commit()
    await session.refresh(slot)
    return slot