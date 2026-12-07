from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.api import dependencies
from app.models import Room, Slots
from app.repositories import rooms as room_repository
from app.schemas import (
    CreateRoomsSchemas,
    CreateSlotsSchemas,
    RoomsSchemas,
    SlotsSchemas,
)
from app.services import rooms as room_service

router = APIRouter(prefix="/rooms")


@router.get("", response_model=list[RoomsSchemas])
async def get_all_rooms(
    session: Annotated[AsyncSession, Depends(db.get_session)],
) -> list[Room]:
    return await room_repository.get_rooms(session)


@router.get("/{room_id}/slots", response_model=list[SlotsSchemas])
async def get_all_slots_for_room(
    room_id: int,
    session: Annotated[AsyncSession, Depends(db.get_session)],
    available_only: bool = False,
) -> list[Slots]:
    room = await room_repository.find_room(room_id, session)
    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="room not found",
        )
    return await room_repository.get_slots_for_room(
        room_id,
        session,
        available_only,
    )


@router.get("/slots", response_model=list[SlotsSchemas])
async def get_all_slots(
    session: Annotated[AsyncSession, Depends(db.get_session)],
    available_only: bool = False,
) -> list[Slots]:
    return await room_repository.get_all_slots(session, available_only)


@router.post(
    "",
    response_model=RoomsSchemas,
    status_code=status.HTTP_201_CREATED,
)
async def create_room(
    payload: CreateRoomsSchemas,
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> Room:
    return await room_service.create_room(
        payload.name,
        payload.capacity,
        session,
    )


@router.post(
    "/{room_id}/slots",
    response_model=SlotsSchemas,
    status_code=status.HTTP_201_CREATED,
)
async def create_slot(
    room_id: int,
    payload: CreateSlotsSchemas,
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> Slots:
    try:
        return await room_service.create_slot(
            room_id,
            payload.starts_at,
            payload.ends_at,
            session,
        )
    except room_service.RoomNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="room not found",
        )


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(dependencies.require_admin)]
)
async def delete_room_by_id(
    room_id: int,
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> None:
    try:
        await room_service.delete_room_by_id(room_id, session)
    except room_service.RoomNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )
    except room_service.SlotIsBooked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room has booked slots",
        )
    return


@router.delete(
    "/slots/{slot_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(dependencies.require_admin)]
)
async def delete_slot_by_id(
    slot_id: int,
    session: Annotated[AsyncSession, Depends(db.get_session)],
) -> None:
    try:
        await room_service.delete_slot_by_id(slot_id, session)
    except room_service.SlotNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Slot not found",
        )
    except room_service.SlotIsBooked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Slot is booked",
        )
    return
