import asyncio

from app.crud import get_current_mood, save_mood
from app.database import engine, session_factory
from app.enums import Mood


async def main():
    try:
        async with session_factory() as session:
            await save_mood(
                session,
                Mood.HAPPY,
                "Аня нашла зал для выставки",
            )

            await save_mood(
                session,
                Mood.SAD,
                "Выставку перенесли на месяц",
            )

            current_mood = await get_current_mood(session)

            if current_mood:
                print(current_mood.mood)
                print(current_mood.reason)

    finally:
        await engine.dispose()


asyncio.run(main())
