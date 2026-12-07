from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.api import dependencies
from app.models import User
from app.schemas import TokenResponse, UserCredentialsSchemas, UserSchemas
from app.services import auth as auth_service

router = APIRouter(prefix="/auth")


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: UserCredentialsSchemas,
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> TokenResponse:
    try:
        user = await auth_service.authenticate_user(
            payload.username,
            payload.password,
            session,
        )
    except auth_service.WrongUsernameOrPassword:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    return TokenResponse(
        access_token=auth_service.create_access_token(user.id),
    )


@router.post(
    "/register",
    response_model=UserSchemas,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: UserCredentialsSchemas,
    session: Annotated[AsyncSession, Depends(db.get_session)]
) -> User:
    try:
        return await auth_service.create_user(
            payload.username,
            payload.password,
            session,
        )
    except auth_service.UserNameIsTaken:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="username is taken",
        )


@router.get("/me", response_model=UserSchemas)
async def me(
    user: Annotated[User, Depends(dependencies.get_current_user)],
) -> User:
    return user
