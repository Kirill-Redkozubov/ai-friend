from fastapi import APIRouter, Depends, HTTPException, Response, Cookie
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.database import get_session
from app.schemas import UserCredentials, UserResponse
from app.security import (
    hash_password,
    generate_session_token,
    hash_token,
)
from app.models import User


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    credentials: UserCredentials,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    password_hash = await run_in_threadpool(
        hash_password, credentials.password
    )

    user = await crud.create_user(
        session,
        credentials.username,
        password_hash,
    )

    if user is None:
        raise HTTPException(
            status_code=409,
            detail="Логин уже занят",
        )

    token = generate_session_token()

    await crud.create_session(
        session,
        user.id,
        hash_token(token),
    )

    await session.commit()
    # оптравляем браузеру токен с загаловком Set-Cookie
    response.set_cookie(
        key="session_token",
        value=token,
        max_age=60 * 60 * 24 * 30,
        httponly=True,
        secure=False,
        samesite="lax",
    )

    return user


async def get_current_user(
    session_token: str | None = Cookie(default=None),
    session: AsyncSession = Depends(get_session),
) -> User:
    if not session_token:
        raise HTTPException(
            status_code=401,
            detail="Необходима авторизация",
        )

    user = await crud.get_user_by_session(
        session,
        hash_token(session_token),
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Недействительная или истекшая сессия",
        )

    return user

# проверка кукисов пользователя
@router.get("/me", response_model=UserResponse)
async def get_me(
    user: User = Depends(get_current_user),
):
    return user