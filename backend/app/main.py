from fastapi import Depends, FastAPI, HTTPException, status
from pydantic_ai.exceptions import ModelAPIError, UnexpectedModelBehavior
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.agent import chat
from app.database import get_session
from app.schemas import MessageCreate, MessageResponse


app = FastAPI(title="AI Friend")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/messages", response_model=list[MessageResponse])
async def get_messages(
    session: AsyncSession = Depends(get_session),
):
    return await crud.get_messages(session)


@app.post("/chat", response_model=MessageResponse)
async def send_message(
    message: MessageCreate,
    session: AsyncSession = Depends(get_session),
):
    try:
        return await chat(session, message.text)

    except (ModelAPIError, UnexpectedModelBehavior) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Не удалось получить ответ от Лизы. Попробуйте позже.",
        ) from error
