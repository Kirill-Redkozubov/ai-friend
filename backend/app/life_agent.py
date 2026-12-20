from pydantic_ai import Agent
import json
from datetime import datetime, timedelta, UTC
from zoneinfo import ZoneInfo
import httpx

from sqlalchemy.ext.asyncio import AsyncSession

from app.agent import model
from app.prompts import LIFE_PROMPT, get_preferences_prompt
from app.schemas import LifeResponse, NewsItem
from app import crud
from app.news import get_news
from app.models import Message


life_agent = Agent(
    model=model,
    instructions=LIFE_PROMPT,
    output_type=LifeResponse,
)

SIMULATION_INTERVAL = timedelta(hours=5)


async def simulate_life(
    session: AsyncSession,
    since: datetime,
) -> tuple[LifeResponse, NewsItem | None]:
    now = datetime.now(ZoneInfo("Europe/Moscow"))

    events = await crud.get_events(session)
    memories = await crud.get_memories(session)
    messages = await crud.get_messages(session, limit=10)
    mood = await crud.get_current_mood(session)
    preferences = await crud.get_preferences(session)

    shared_links = await crud.get_shared_news_links(session)

    try:
        news = await get_news(30) # тест. уменьшить!
    except httpx.HTTPError:
        news = []

    news = [
        item for item in news
        if item.link not in shared_links
    ]

    events_text = "\n".join(
        f"{event.event_date}: {event.description}"
        for event in events
    )

    messages_text = "\n".join(
        f"{message.role}: {message.content}"
        for message in messages
    )

    news_data = [
        {
            "id": index,
            "title": item.title,
            "summary": item.summary,
            "published": item.published.isoformat(),
        }
        for index, item in enumerate(news, start=1)
    ]

    context = f"""
    Текущее время: {now}
    Начало периода симуляции: {since.astimezone(now.tzinfo)}

    Текущее настроение: {mood.mood if mood else "calm"}
    Причина настроения: {mood.reason if mood else "Обычный день"}
    Настройки: {get_preferences_prompt(preferences)}

    Предыдущие события:
    {events_text or "Предыдущих событий нет"}

    Информация о пользователе:
    {json.dumps(memories, ensure_ascii=False)}

    Последние сообщения:
    {messages_text or "Сообщений нет"}

    Новости:
    {json.dumps(news_data, ensure_ascii=False)}
    """

    result = await life_agent.run(context)

    life = result.output
    selected_news = None

    if life.message and life.news_id is not None:
        if 1 <= life.news_id <= len(news):
            selected_news = news[life.news_id - 1]

    return life, selected_news


async def resume_chat(session: AsyncSession) -> Message | None:
    state = await crud.get_app_state(session)

    now = datetime.now(UTC)
    absence = now - state.last_visit_at

    state.last_visit_at = now

    if state.last_simulation_at is None:
        state.last_simulation_at = now
        await session.commit()
        return None

    if now - state.last_simulation_at < SIMULATION_INTERVAL:
        await session.commit()
        return None

    life, selected_news = await simulate_life(
        session, state.last_simulation_at
    )

    await crud.save_events(session, life.events, commit=False)

    if life.mood:
        await crud.save_mood(
            session,
            life.mood.mood,
            life.mood.reason,
            commit=False,
        )

    message = None

    if life.message and absence >= SIMULATION_INTERVAL:
        message = await crud.save_message(
            session,
            "assistant",
            life.message,
            selected_news,
            commit=False,
        )

    state.last_simulation_at = now

    await session.commit()

    return message