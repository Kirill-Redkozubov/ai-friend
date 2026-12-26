from sqlalchemy import select, func, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, UTC, timedelta

from app.models import (
    Message,
    Memory,
    MoodHistory,
    Event,
    AppState,
    User,
    UserSession,
    News,
)
from app.enums import Mood
from app.schemas import LifeEvent, Preferences, NewsItem


# история переписки
async def save_message(
    session: AsyncSession,
    user_id: int,
    role: str,
    content: str,
    news: NewsItem | None = None,
    commit: bool = True,
) -> Message:
    message = Message(
        user_id=user_id,
        role=role,
        content=content,
        news=news.model_dump(mode="json") if news else None,
    )

    session.add(message)

    if commit:
        await session.commit()

    return message

async def get_messages(
    session: AsyncSession,
    user_id: int,
    limit: int = 20,
) -> list[Message]:
    query = (
        select(Message)
        .where(Message.user_id == user_id)
        .order_by(Message.id.desc())
        .limit(limit)
    )

    result = await session.scalars(query)

    return list(reversed(result.all()))

# постоянные факты о собеседнике
async def save_memory(
    session: AsyncSession,
    user_id: int,
    key: str,
    value: str,
) -> None:
    query = insert(Memory).values(
        user_id=user_id,
        key=key,
        value=value,
    )

    query = query.on_conflict_do_update(
        index_elements=[Memory.user_id, Memory.key],
        set_={
            "value": query.excluded.value,
            "updated_at": func.now(),
        },
    )

    await session.execute(query)
    await session.commit()

async def get_memories(
    session: AsyncSession,
    user_id: int,
) -> dict[str, str]:
    query = (
        select(Memory.key, Memory.value)
        .where(Memory.user_id == user_id)
    )

    result = await session.execute(query)

    return dict(result.all())

# настроение модели
async def save_mood(
    session: AsyncSession,
    user_id: int,
    mood: Mood,
    reason: str,
    commit: bool = True,
) -> MoodHistory:
    record = MoodHistory(
        user_id=user_id,
        mood=mood.value,
        reason=reason,
    )

    session.add(record)

    if commit:
        await session.commit()

    return record

async def get_current_mood(
    session: AsyncSession,
    user_id: int,
) -> MoodHistory | None:
    query = (
        select(MoodHistory)
        .where(MoodHistory.user_id == user_id)
        .order_by(MoodHistory.id.desc())
        .limit(1)
    )

    return await session.scalar(query)

# сохранение и получение событий жизни модели
async def save_events(
    session: AsyncSession,
    events: list[LifeEvent],
    commit: bool = True,
) -> None:
    session.add_all(
        [
            Event(
                description=event.description,
                event_date=event.event_date,
            )
            for event in events
        ]
    )

    if commit:
        await session.commit()

async def get_events(
    session: AsyncSession,
    limit: int = 15,
) -> list[Event]:
    stmt = (
        select(Event)
        .order_by(Event.event_date.desc(), Event.id.desc())
        .limit(limit)
    )

    result = await session.scalars(stmt)

    return list(reversed(result.all()))

# получение даты последней симуляции
async def get_app_state(session: AsyncSession) -> AppState:
    query = (
        select(AppState)
        .where(AppState.id == 1)
        .with_for_update()
    )

    return (await session.scalars(query)).one()

# поиск ссылок из сообщений на новости
async def get_shared_news_links(
    session: AsyncSession,
    user_id: int,
) -> set[str]:
    link = Message.news["link"].astext

    stmt = (
        select(link)
        .where(
            Message.user_id == user_id,
            link.is_not(None),
        )
    )

    result = await session.scalars(stmt)

    return set(result.all())

# для получения свежих новостей из бд с учетом уже переданных пользователю
async def get_available_news(
    session: AsyncSession,
    user_id: int,
    limit: int = 15,
) -> list[News]:
    shared_links = await get_shared_news_links(session, user_id)

    since = datetime.now(UTC) - timedelta(hours=24)

    query = (
        select(News)
        .where(
            News.published >= since,
            News.link.not_in(shared_links),
        )
        .order_by(News.published.desc())
        .limit(limit)
    )

    result = await session.scalars(query)

    return list(result.all())


# для сохранения новостей из RSS
async def save_news(
    session: AsyncSession,
    news: list[NewsItem],
    commit: bool = True,
) -> None:
    if not news:
        return

    query = insert(News).values(
        [item.model_dump() for item in news]
    )

    query = query.on_conflict_do_nothing(
        index_elements=[News.link]
    )

    await session.execute(query)

    if commit:
        await session.commit()

# настройки Лизы
async def get_preferences(
    session: AsyncSession,
    user_id: int,
) -> Preferences:
    query = select(User.preferences).where(User.id == user_id)

    preferences = await session.scalar(query)

    if preferences is None:
        return Preferences()

    return Preferences.model_validate(preferences)

async def save_preferences(
    session: AsyncSession,
    user_id: int,
    preferences: Preferences | None,
) -> Preferences:
    user = await session.get(User, user_id)

    if user is None:
        raise ValueError("Пользователь не найден")

    user.preferences = preferences.model_dump() if preferences else None

    await session.commit()

    return preferences if preferences else Preferences()

# авторизэйшон
async def get_user_by_username(
    session: AsyncSession,
    username: str,
) -> User | None:
    stmt = select(User).where(User.username == username.lower())

    return await session.scalar(stmt)

async def create_user(
    session: AsyncSession,
    username: str,
    password_hash: str,
) -> User | None:
    stmt = (
        insert(User)
        .values(
            username=username.lower(),
            password_hash=password_hash,
        )
        .on_conflict_do_nothing(
            index_elements=[User.username]
        )
        .returning(User)
    )

    return await session.scalar(stmt)

# сессия куки
async def create_session(
    session: AsyncSession,
    user_id: int,
    token_hash: str,
) -> UserSession:
    user_session = UserSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    session.add(user_session)

    return user_session

# получить юзера по токену из куки
async def get_user_by_session(
    session: AsyncSession,
    token_hash: str,
) -> User | None:
    stmt = (
        select(User)
        .join(UserSession)
        .where(
            UserSession.token_hash == token_hash,
            UserSession.expires_at > datetime.now(UTC),
        )
    )

    return await session.scalar(stmt)


async def delete_session(
    session: AsyncSession,
    token_hash: str,
) -> None:
    stmt = delete(UserSession).where(
        UserSession.token_hash == token_hash
    )

    await session.execute(stmt)
    await session.commit()

async def delete_expired_sessions(
    session: AsyncSession,
) -> None:
    stmt = delete(UserSession).where(
        UserSession.expires_at <= datetime.now(UTC)
    )

    await session.execute(stmt)

# проверка на нового пользователя
async def has_messages(
    session: AsyncSession,
    user_id: int,
) -> bool:
    query = select(
        select(Message.id)
        .where(Message.user_id == user_id)
        .exists()
    )

    return bool(await session.scalar(query))