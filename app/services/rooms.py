from datetime import datetime

from psycopg.errors import ForeignKeyViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Room, Slots
from app.repositories import rooms as room_repository


class RoomNotFound(Exception):
    pass


class SlotNotFound(Exception):
    pass


class SlotIsBooked(Exception):
    pass


async def _delete_and_commit(
    to_delete: Room | Slots,
    session: AsyncSession,
) -> None:
    await session.delete(to_delete)

    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()

        if (
            isinstance(exc.orig, ForeignKeyViolation)
            and exc.orig.diag.constraint_name == "bookings_slot_id_fkey"
        ):
            raise SlotIsBooked

        raise


async def delete_room_by_id(room_id: int, session: AsyncSession) -> None:
    room = await session.get(Room, room_id)
    if room is None:
        raise RoomNotFound
    await _delete_and_commit(room, session)


async def delete_slot_by_id(slot_id: int, session: AsyncSession) -> None:
    slot = await session.get(Slots, slot_id)
    if slot is None:
        raise SlotNotFound
    await _delete_and_commit(slot, session)


async def create_room(
    name: str,
    capacity: int | None,
    session: AsyncSession,
) -> Room:
    room = Room(name=name, capacity=capacity)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


async def create_slot(
    room_id: int,
    starts_at: datetime,
    ends_at: datetime,
    session: AsyncSession,
) -> Slots:
    room = await room_repository.find_room(room_id, session)
    if room is None:
        raise RoomNotFound
    slot = Slots(room_id=room_id, starts_at=starts_at, ends_at=ends_at)
    session.add(slot)
    await session.commit()
    await session.refresh(slot)
    return slot
