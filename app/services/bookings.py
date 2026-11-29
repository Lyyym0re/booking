from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.bookings import find_slot, add_booking
from sqlalchemy.exc import IntegrityError
from psycopg.errors import UniqueViolation
from app.models import Booking


class SlotAlreadyBooked(Exception):
    pass

class SlotNotFound(Exception):
    pass

async def book_slot(slot_id: int, session: AsyncSession) -> Booking:
    slot = await find_slot(slot_id, session)
    if slot is None:
        raise SlotNotFound()

    booking = Booking(slot_id=slot_id)
    await add_booking(booking, session)
    try:
        await session.commit()

    except IntegrityError as exc:
        await session.rollback()

        if (
            isinstance(exc.orig, UniqueViolation)
            and exc.orig.diag.constraint_name == "uq_bookings_slot_id"
        ):
            raise SlotAlreadyBooked
        raise

    await session.refresh(booking)
    return booking