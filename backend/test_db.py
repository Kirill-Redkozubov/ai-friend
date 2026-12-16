import asyncio

from app.crud import save_memory, get_memories
from app.database import engine, session_factory


async def main():
    try:
        async with session_factory() as session:
            await save_memory(session, "user_name", "Миша")
            await save_memory(session, "user_age", "25")
            await save_memory(session, "user_location", "Таиланд")

            memories = await get_memories(session)
            print("До обновления:", memories)

            await save_memory(session, "user_name", "Кирилл")
            await save_memory(session, "user_location", "Москва")

            memories = await get_memories(session)
            print("После обновления:", memories)

    finally:
        await engine.dispose()


asyncio.run(main())