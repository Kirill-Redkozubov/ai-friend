from app import crud
from app.config import settings
from app.database import get_session
from app.models import User
from app.schemas import UserCredentials, UserResponse
from app.security import (
    generate_session_token,
    hash_password,
    hash_token,
    verify_password,
)
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["Auth"])

DUMMY_HASH = hash_password("dummy-password-for-verification")


async def start_session(
    session: AsyncSession,
    user_id: int,
    response: Response,
) -> None:
    token = generate_session_token()

    await crud.delete_expired_sessions(session)

    await crud.create_session(
        session,
        user_id,
        hash_token(token),
    )

    await session.commit()

    response.set_cookie(
        key="session_token",
        value=token,
        max_age=60 * 60 * 24 * 30,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
    )


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    credentials: UserCredentials,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    password_hash = await run_in_threadpool(hash_password, credentials.password)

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

    await start_session(session, user.id, response)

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


@router.post("/login", response_model=UserResponse)
async def login(
    credentials: UserCredentials,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    user = await crud.get_user_by_username(
        session,
        credentials.username,
    )

    password_hash = user.password_hash if user else DUMMY_HASH

    valid_password = await run_in_threadpool(
        verify_password,
        credentials.password,
        password_hash,
    )

    if user is None or not valid_password:
        raise HTTPException(
            status_code=401,
            detail="Неверный логин или пароль",
        )

    await start_session(session, user.id, response)

    return user


@router.post("/logout", status_code=204)
async def logout(
    response: Response,
    session_token: str | None = Cookie(default=None),
    session: AsyncSession = Depends(get_session),
):
    if session_token:
        await crud.delete_session(
            session,
            hash_token(session_token),
        )

    response.delete_cookie(key="session_token")
