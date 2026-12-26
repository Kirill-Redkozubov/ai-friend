import asyncio
from time import perf_counter

from sqlalchemy import select, func

from app import crud
from app.database import session_factory
from app.life_agent import update_life
from app.models import Event, News, Message, MoodHistory


async def print_state(session):
    state = await crud.get_app_state(session)

    print(f"Последняя симуляция: {state.last_simulation_at}")

    for model in (Event, News, Message, MoodHistory):
        count = await session.scalar(
            select(func.count()).select_from(model)
        )

        print(f"{model.__tablename__}: {count}")

    await session.commit()


async def main():
    async with session_factory() as session:
        print("\n--- До симуляции ---")
        await print_state(session)

        print("\n--- Первый запуск ---")

        start = perf_counter()

        await update_life(session)

        print(f"Время выполнения: {perf_counter() - start:.2f} сек.")

        await print_state(session)

        print("\n--- Последние события ---")

        events = await crud.get_events(session, limit=5)

        for event in events:
            print(f"{event.event_date} — {event.description}")

        print("\n--- Повторный запуск ---")

        start = perf_counter()

        await update_life(session)

        print(f"Время выполнения: {perf_counter() - start:.2f} сек.")

        await print_state(session)


if __name__ == "__main__":
    asyncio.run(main())