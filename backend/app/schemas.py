from datetime import datetime, date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.enums import Mood


class NewsItem(BaseModel):
    title: str
    summary: str
    link: str
    image: str | None = None
    published: datetime


class MessageCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1, max_length=4000)


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: Literal["user", "assistant"]
    text: str = Field(validation_alias="content")
    news: NewsItem | None = None
    created_at: datetime


class MoodResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    mood: Mood = Mood.CALM
    reason: str = "Обычный день"


class ChatResponse(BaseModel):
    message: MessageResponse
    mood: MoodResponse


class LifeEvent(BaseModel):
    description: str
    event_date: date


class LifeResponse(BaseModel):
    events: list[LifeEvent]
    mood: MoodResponse | None = None
    message: str | None = None
    news_id: int | None = None


class Preferences(BaseModel):
    response_length: Literal["short", "normal", "long"] = "normal"
    initiative: Literal["low", "medium", "high"] = "medium"
    allow_profanity: bool = True
    allow_emoji: bool = True


class UserCredentials(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$",
    )
    password: str = Field(min_length=8, max_length=15)


class UserResponse(BaseModel):
    id: int
    username: str
    messages_used: int

    model_config = ConfigDict(from_attributes=True)