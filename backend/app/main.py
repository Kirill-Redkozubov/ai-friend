from fastapi import Depends, FastAPI, HTTPException, status
import asyncio
from fastapi.middleware.cors import CORSMiddleware
from pydantic_ai.exceptions import ModelAPIError, UnexpectedModelBehavior
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.agent import chat, welcome_message
from app.database import get_session
from app.models import User
from app.schemas import (
    MessageCreate,
    MessageResponse,
    MoodResponse,
    ChatResponse,
    Preferences,
)
from app.life_agent import update_life
from app.auth import router as auth_router, get_current_user

app = FastAPI(title="AI Friend")
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://10.151.16.167:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/messages", response_model=list[MessageResponse])
async def get_messages(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return await crud.get_messages(session, user.id)


@app.post("/chat", response_model=ChatResponse)
async def send_message(
    message: MessageCreate,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    try:
        response = await chat(session, user.id, message.text)

        mood = await crud.get_current_mood(session, user.id)

        return ChatResponse(
            message=MessageResponse.model_validate(response),
            mood=MoodResponse.model_validate(mood) if mood else MoodResponse(),
        )

    except (ModelAPIError, UnexpectedModelBehavior) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Не удалось получить ответ от Лизы. Попробуйте позже.",
        ) from error


@app.get("/mood", response_model=MoodResponse)
async def get_mood(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    mood = await crud.get_current_mood(session, user.id)

    return mood or MoodResponse()


welcome_lock = asyncio.Lock()

# обновление жизни и первое знакомство
@app.post("/chat/resume", response_model=MessageResponse | None)
async def resume(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    try:
        await update_life(session)

        if await crud.has_messages(session, user.id):
            return None

        async with welcome_lock:
            if await crud.has_messages(session, user.id):
                return None

            return await welcome_message(session, user.id)

    except (ModelAPIError, UnexpectedModelBehavior) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Не удалось обновить состояние Лизы.",
        ) from error

# настройки общения Лизы
@app.get("/preferences", response_model=Preferences)
async def get_preferences(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return await crud.get_preferences(session, user.id)


@app.put("/preferences", response_model=Preferences)
async def update_preferences(
    preferences: Preferences | None = None,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return await crud.save_preferences(
        session,
        user.id,
        preferences,
    )
