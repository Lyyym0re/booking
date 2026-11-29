from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import RoomsSchemas
from app.db import get_session
from typing import Annotated
from app.repositories.rooms import get_rooms
from app.models import Room


router = APIRouter(prefix="/rooms")

@router.get("", response_model=list[RoomsSchemas])
async def get_all_rooms(session: Annotated[AsyncSession, Depends(get_session)]) -> list[Room]:
    return await get_rooms(session)