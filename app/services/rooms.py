from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from psycopg.errors import ForeignKeyViolation
from app.models import Room, Slots
from app.repositories.rooms import delete_room_by_id_rep, delete_slot_by_id_rep


class RoomNotFound(Exception):
    pass


class RoomHasBookedSlots(Exception):
    pass


class SlotNotFound(Exception):
    pass


class SlotIsBooked(Exception):
    pass


async def delete_room_by_id_ser(room_id: int, session: AsyncSession) -> None:
    room = await session.get(Room, room_id)
    if room is None:
        raise RoomNotFound
    await delete_room_by_id_rep(room, session)

    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()

        if (
                isinstance(exc.orig, ForeignKeyViolation)
                and exc.orig.diag.constraint_name == "bookings_slot_id_fkey"
        ):
            raise RoomHasBookedSlots

        raise


async def delete_slot_by_id_ser(slot_id: int, session:AsyncSession) -> None:
    slot = await session.get(Slots, slot_id)
    if slot is None:
        raise SlotNotFound
    await delete_slot_by_id_rep(slot, session)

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