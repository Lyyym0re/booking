from typing import Annotated
from fastapi import APIRouter, status, Depends, HTTPException
from app.schemas import CreateBookingSchemas, BookingSchemas
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_session
from app.models import Booking, User
from app.services.bookings import book_slot, SlotNotFound, SlotAlreadyBooked, delete_book_slot, BookingNotFound, BookingAccessDenied
from app.repositories.bookings import get_bookings_by_user_rep
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/bookings")


@router.post("", status_code=status.HTTP_201_CREATED, response_model=BookingSchemas)
async def booking_slot(
        payload: CreateBookingSchemas,
        session: Annotated[AsyncSession, Depends(get_session)],
        user: Annotated[User, Depends(get_current_user)]
) -> Booking:
    try:
        return await book_slot(payload.slot_id, user.id, session)
    except SlotNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="slot not found")
    except SlotAlreadyBooked:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="slot is already booked")


@router.get("", response_model=list[BookingSchemas])
async def get_booking_by_user(
        session: Annotated[AsyncSession, Depends(get_session)],
        user: Annotated[User, Depends(get_current_user)]
) -> list[Booking]:
    return await get_bookings_by_user_rep(user, session)


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking(
        booking_id: int,
        session: Annotated[AsyncSession, Depends(get_session)],
        user: Annotated[User, Depends(get_current_user)]
) -> None:
    try:
        await delete_book_slot(booking_id, user.id, session)
    except BookingNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="booking not found")
    except BookingAccessDenied:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="booking access denied")
