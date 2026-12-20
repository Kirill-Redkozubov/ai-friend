import asyncio
from datetime import datetime, timedelta, UTC

from app.database import session_factory, engine
from app.life_agent import simulate_life


async def main():
    since = datetime.now(UTC) - timedelta(days=2)

    async with session_factory() as session:
        life, selected_news = await simulate_life(session, since)

        print(life.model_dump_json(indent=4))

        if selected_news:
            print("\nВыбранная новость:")
            print(selected_news.model_dump_json(indent=4))

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())