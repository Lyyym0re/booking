from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import RoomsSchemas, SlotsSchemas, CreateRoomsSchemas, CreateSlotsSchemas
from app.db import get_session
from typing import Annotated
from app.repositories.rooms import get_rooms, get_slots_for_room, find_room, create_room_rep, create_slots_rep
from app.models import Room, Slots

router = APIRouter(prefix="/rooms")


@router.get("", response_model=list[RoomsSchemas])
async def get_all_rooms(session: Annotated[AsyncSession, Depends(get_session)]) -> list[Room]:
    return await get_rooms(session)


@router.get("/{room_id}/slots", response_model=list[SlotsSchemas])
async def get_all_slots_for_room(
        room_id: int,
        session: Annotated[AsyncSession, Depends(get_session)],
        available_only: bool = False,
) -> list[Slots]:
    room = await find_room(room_id, session)
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="room not found")
    return await get_slots_for_room(room_id, session, available_only)


@router.post("", response_model=RoomsSchemas, status_code=status.HTTP_201_CREATED)
async def create_room(
        payload: CreateRoomsSchemas,
        session: Annotated[AsyncSession, Depends(get_session)]
) -> Room:
    return await create_room_rep(payload.name, payload.capacity, session)


@router.post("/{room_id}/slots", response_model=SlotsSchemas, status_code=status.HTTP_201_CREATED)
async def create_slots(
        room_id: int,
        payload: CreateSlotsSchemas,
        session: Annotated[AsyncSession, Depends(get_session)]
) -> Slots:
    room = await find_room(room_id, session)
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="room not found")
    return await create_slots_rep(room_id, payload.starts_at, payload.ends_at, session)
