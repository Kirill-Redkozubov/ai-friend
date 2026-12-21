from fastapi import Depends, FastAPI, HTTPException, status
import asyncio
from fastapi.middleware.cors import CORSMiddleware
from pydantic_ai.exceptions import ModelAPIError, UnexpectedModelBehavior
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.agent import chat
from app.database import get_session
from app.schemas import (
    MessageCreate,
    MessageResponse,
    MoodResponse,
    ChatResponse,
    Preferences,
)
from app.life_agent import resume_chat
from app.auth import router as auth_router


app = FastAPI(title="AI Friend")
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://10.151.16.167:5173",
    ],
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/messages", response_model=list[MessageResponse])
async def get_messages(
    session: AsyncSession = Depends(get_session),
):
    return await crud.get_messages(session)


@app.post("/chat", response_model=ChatResponse)
async def send_message(
    message: MessageCreate,
    session: AsyncSession = Depends(get_session),
):
    try:
        response = await chat(session, message.text)
        mood = await crud.get_current_mood(session)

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
):
    mood = await crud.get_current_mood(session)

    return mood or MoodResponse()


resume_lock = asyncio.Lock()

# создание жизненных событий Лизы и получение новостей города
@app.post("/chat/resume", response_model=MessageResponse | None)
async def resume(session: AsyncSession = Depends(get_session)):
    async with resume_lock:
        return await resume_chat(session)

# настройки общения Лизы
@app.get("/preferences", response_model=Preferences)
async def get_preferences(
    session: AsyncSession = Depends(get_session),
):
    return await crud.get_preferences(session)

@app.put("/preferences", response_model=Preferences)
async def update_preferences(
    preferences: Preferences | None = None,
    session: AsyncSession = Depends(get_session),
):
    return await crud.save_preferences(session, preferences)
