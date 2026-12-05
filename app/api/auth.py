from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas import UserSchemas, UserCredentialsSchemas, TokenResponse
from app.db import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from app.models import User
from app.services.auth import WrongUsernameOrPassword, check_correct_user, UserNameIsTaken, create_user, create_access_token
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/auth")


@router.post("/login", response_model=TokenResponse)
async def login(
        payload : UserCredentialsSchemas,
        session: Annotated[AsyncSession, Depends(get_session)]
) -> TokenResponse:
    try:
        user = await check_correct_user(payload.username, payload.password, session)
    except WrongUsernameOrPassword:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    return TokenResponse(access_token=create_access_token(user.id))

@router.post("/register", response_model=UserSchemas, status_code=status.HTTP_201_CREATED)
async def register(
        payload: UserCredentialsSchemas,
        session: Annotated[AsyncSession, Depends(get_session)]
) -> User:
    try:
        return await create_user(payload.username, payload.password, session)
    except UserNameIsTaken:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="username is taken")


@router.get("/me", response_model=UserSchemas)
async def me(
        user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_session)]
) -> User:
    return user
