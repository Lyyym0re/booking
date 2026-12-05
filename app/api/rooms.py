from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import RoomsSchemas, SlotsSchemas, CreateRoomsSchemas, CreateSlotsSchemas
from app.db import get_session
from typing import Annotated
from app.repositories.rooms import get_rooms, get_slots_for_room, find_room, create_room_rep, create_slots_rep, get_all_slots_rep
from app.models import Room, Slots
from app.api.dependencies import require_admin
from app.services.rooms import delete_room_by_id_ser, RoomNotFound, RoomHasBookedSlots, delete_slot_by_id_ser, SlotNotFound, SlotIsBooked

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


@router.get("/slots", response_model=list[SlotsSchemas])
async def get_all_slots(
        session: Annotated[AsyncSession, Depends(get_session)],
        available_only: bool = False,
) -> list[Slots]:
    return await get_all_slots_rep(session, available_only)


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


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)]
)
async def delete_room_by_id(
        room_id: int,
        session: Annotated[AsyncSession, Depends(get_session)]
) -> None:
    try:
        await delete_room_by_id_ser(room_id, session)
    except RoomNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    except RoomHasBookedSlots:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Room has booked slots")
    return


@router.delete(
    "/slots/{slot_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)]
)
async def delete_slot_by_id(
        slot_id: int,
        session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    try:
        await delete_slot_by_id_ser(slot_id, session)
    except SlotNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Slot not found")
    except SlotIsBooked:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slot is booked")
    return