from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Room, Slots, Booking


async def get_rooms(session: AsyncSession) -> list[Room]:
    result = await session.scalars(select(Room))
    return list(result)


async def find_room(room_id: int, session: AsyncSession) -> Room | None:
    return await session.get(Room, room_id)


async def get_slots_for_room(
    room_id: int,
    session: AsyncSession,
    available_only: bool,
) -> list[Slots]:
    if not available_only:
        result = await session.scalars(
            select(Slots).where(Slots.room_id == room_id),
        )
    else:
        has_booking = (
            select(Booking.id).where(Booking.slot_id == Slots.id).exists()
        )
        result = await session.scalars(
            select(Slots).where(~has_booking, Slots.room_id == room_id),
        )
    return list(result)


async def get_all_slots(
    session: AsyncSession,
    available_only: bool,
) -> list[Slots]:
    if not available_only:
        result = await session.scalars(select(Slots))
    else:
        has_booking = (
            select(Booking.id).where(Booking.slot_id == Slots.id).exists()
        )
        result = await session.scalars(select(Slots).where(~has_booking))
    return list(result)
