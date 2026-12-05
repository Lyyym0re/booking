from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Room, Slots, Booking
from datetime import datetime


async def get_rooms(session: AsyncSession) -> list[Room]:
    result = await session.scalars(select(Room))
    return list(result)


async def find_room(room_id: int, session: AsyncSession) -> Room | None:
    return await session.get(Room, room_id)


async def get_slots_for_room(room_id: int, session: AsyncSession, available_only: bool) -> list[Slots]:
    if not available_only:
        result = await session.scalars(select(Slots).where(Slots.room_id == room_id))
    else:
        has_booking = select(Booking.id).where(Booking.slot_id == Slots.id).exists()
        result = await session.scalars(select(Slots).where(~has_booking, Slots.room_id == room_id))
    return list(result)


async def get_all_slots_rep(session: AsyncSession, available_only: bool) -> list[Slots]:
    if not available_only:
        result = await session.scalars(select(Slots))
    else:
        has_booking = select(Booking.id).where(Booking.slot_id == Slots.id).exists()
        result = await session.scalars(select(Slots).where(~has_booking))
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


async def delete_room_by_id_rep(room: Room, session: AsyncSession) -> None:
    await session.delete(room)


async def delete_slot_by_id_rep(slot: Slots, session: AsyncSession) -> None:
    await session.delete(slot)