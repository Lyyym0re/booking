from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.bookings import find_slot, add_booking, find_booking, delete_booking_mark
from sqlalchemy.exc import IntegrityError
from psycopg.errors import UniqueViolation
from app.models import Booking


class SlotAlreadyBooked(Exception):
    pass


class SlotNotFound(Exception):
    pass


class BookingNotFound(Exception):
    pass


class BookingAccessDenied(Exception):
    pass


async def book_slot(slot_id: int, user_id: int, session: AsyncSession) -> Booking:
    slot = await find_slot(slot_id, session)
    if slot is None:
        raise SlotNotFound()

    booking = Booking(slot_id=slot_id, user_id=user_id)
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


async def delete_book_slot(booking_id: int, user_id: int, session: AsyncSession) -> None:
    booking = await find_booking(booking_id, session)
    if booking is None:
        raise BookingNotFound
    if booking.user_id != user_id:
        raise BookingAccessDenied
    await delete_booking_mark(booking, session)
    await session.commit()
    return
