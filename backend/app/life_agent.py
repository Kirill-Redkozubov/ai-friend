import json
from datetime import datetime, timedelta, UTC
from zoneinfo import ZoneInfo

import httpx
from pydantic_ai import Agent
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.agent import model
from app.news import get_news
from app.prompts import LIFE_PROMPT
from app.schemas import LifeResponse, NewsItem


life_agent = Agent(
    model=model,
    instructions=LIFE_PROMPT,
    output_type=LifeResponse,
)


SIMULATION_INTERVAL = timedelta(hours=5)


# Генерация событий жизни Лизы
async def simulate_life(
    session: AsyncSession,
    since: datetime,
    news: list[NewsItem],
) -> LifeResponse:
    now = datetime.now(ZoneInfo("Europe/Moscow"))

    events = await crud.get_events(session)

    events_text = "\n".join(
        f"{event.event_date}: {event.description}"
        for event in events
    )

    news_data = [
        {
            "title": item.title,
            "summary": item.summary,
            "published": item.published.isoformat(),
        }
        for item in news
    ]

    context = f"""
    Текущее время: {now}
    Начало периода симуляции: {since.astimezone(now.tzinfo)}

    Предыдущие события:
    {events_text or "Предыдущих событий нет"}

    Новости:
    {json.dumps(news_data, ensure_ascii=False)}
    """

    result = await life_agent.run(context)

    return result.output


# Обновление общей жизни Лизы и городских новостей
async def update_life(session: AsyncSession) -> None:
    state = await crud.get_app_state(session)

    now = datetime.now(UTC)

    if (
        state.last_simulation_at is not None
        and now - state.last_simulation_at < SIMULATION_INTERVAL
    ):
        await session.commit()
        return

    since = state.last_simulation_at or now - SIMULATION_INTERVAL

    try:
        news = await get_news(15)
    except httpx.HTTPError:
        news = []

    life = await simulate_life(session, since, news)

    await crud.save_events(
        session, life.events, commit=False
    )

    await crud.save_news(
        session, news, commit=False
    )

    state.last_simulation_at = now

    await session.commit()