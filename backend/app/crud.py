from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Message, Memory


async def save_message(
    session: AsyncSession,
    role: str,
    content: str,
) -> Message:
    message = Message(
        role=role,
        content=content,
    )

    session.add(message)
    await session.commit()

    return message


async def get_messages(
    session: AsyncSession,
    limit: int = 20,
) -> list[Message]:
    query = (
        select(Message)
        .order_by(Message.id.desc())
        .limit(limit)
    )

    result = await session.scalars(query)

    return list(reversed(result.all()))


async def save_memory(
    session: AsyncSession,
    key: str,
    value: str,
) -> None:
    query = insert(Memory).values(
        key=key,
        value=value,
    )

    query = query.on_conflict_do_update(
        index_elements=[Memory.key],
        set_={
            "value": query.excluded.value,
            "updated_at": func.now(),
        },
    )

    await session.execute(query)
    await session.commit()


async def get_memories(
    session: AsyncSession,
) -> dict[str, str]:
    query = select(Memory.key, Memory.value)

    result = await session.execute(query)

    return dict(result.all())