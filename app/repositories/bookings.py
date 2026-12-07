from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Slots, Booking, User


async def find_slot(slot_id: int, session: AsyncSession) -> Slots | None:
    return await session.get(Slots, slot_id)


async def add_booking(booking: Booking, session: AsyncSession) -> Booking:
    session.add(booking)
    return booking


async def find_booking(
    booking_id: int,
    session: AsyncSession,
) -> Booking | None:
    return await session.get(Booking, booking_id)


async def delete_booking_mark(booking: Booking, session: AsyncSession) -> None:
    await session.delete(booking)


async def get_bookings_by_user_rep(
    user: User,
    session: AsyncSession,
) -> list[Booking]:
    return list(
        await session.scalars(
            select(Booking).where(Booking.user_id == user.id)
        )
    )
