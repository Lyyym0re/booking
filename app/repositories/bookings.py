from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Slots, Booking


async def find_slot(slot_id: int, session: AsyncSession) -> Slots | None:
    return await session.get(Slots, slot_id)


async def add_booking(booking: Booking, session: AsyncSession) -> Booking:
    session.add(booking)
    return booking


async def find_booking(booking_id: int, session: AsyncSession) -> Booking | None:
    return await session.get(Booking, booking_id)


async def delete_booking_mark(booking: Booking, session: AsyncSession) -> None:
    await session.delete(booking)
