from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.api import dependencies
from app.models import Booking, User
from app.repositories import bookings as booking_repository
from app.schemas import BookingSchemas, CreateBookingSchemas
from app.services import bookings as booking_service

router = APIRouter(prefix="/bookings")


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingSchemas,
)
async def booking_slot(
    payload: CreateBookingSchemas,
    session: Annotated[AsyncSession, Depends(db.get_session)],
    user: Annotated[User, Depends(dependencies.get_current_user)]
) -> Booking:
    try:
        return await booking_service.book_slot(
            payload.slot_id,
            user.id,
            session,
        )
    except booking_service.SlotNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="slot not found",
        )
    except booking_service.SlotAlreadyBooked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="slot is already booked",
        )


@router.get("", response_model=list[BookingSchemas])
async def get_booking_by_user(
    session: Annotated[AsyncSession, Depends(db.get_session)],
    user: Annotated[User, Depends(dependencies.get_current_user)]
) -> list[Booking]:
    return await booking_repository.get_bookings_by_user_rep(user, session)


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking(
    booking_id: int,
    session: Annotated[AsyncSession, Depends(db.get_session)],
    user: Annotated[User, Depends(dependencies.get_current_user)]
) -> None:
    try:
        await booking_service.cancel_booking(booking_id, user.id, session)
    except booking_service.BookingNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="booking not found",
        )
    except booking_service.BookingAccessDenied:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="booking access denied",
        )
