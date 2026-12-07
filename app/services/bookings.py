from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking
from app.repositories import bookings as booking_repository


class SlotAlreadyBooked(Exception):
    pass


class SlotNotFound(Exception):
    pass


class BookingNotFound(Exception):
    pass


class BookingAccessDenied(Exception):
    pass


async def book_slot(
    slot_id: int,
    user_id: int,
    session: AsyncSession,
) -> Booking:
    slot = await booking_repository.find_slot(slot_id, session)
    if slot is None:
        raise SlotNotFound()

    booking = Booking(slot_id=slot_id, user_id=user_id)
    await booking_repository.add_booking(booking, session)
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


async def cancel_booking(
    booking_id: int,
    user_id: int,
    session: AsyncSession,
) -> None:
    booking = await booking_repository.find_booking(booking_id, session)
    if booking is None:
        raise BookingNotFound
    if booking.user_id != user_id:
        raise BookingAccessDenied
    await booking_repository.delete_booking_mark(booking, session)
    await session.commit()
    return
