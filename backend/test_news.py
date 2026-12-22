import asyncio

from sqlalchemy import select, func

from app import crud
from app.database import session_factory
from app.models import News
from app.news import get_news
from app.schemas import NewsItem


async def main():
    news = await get_news(15)

    print(f"Получено новостей из RSS: {len(news)}")

    async with session_factory() as session:
        count_query = select(func.count()).select_from(News)

        before = await session.scalar(count_query)
        print(f"Новостей в БД до сохранения: {before}")

        await crud.save_news(session, news)

        after = await session.scalar(count_query)
        print(f"Новостей в БД после сохранения: {after}")

        await crud.save_news(session, news)

        repeated = await session.scalar(count_query)
        print(f"После повторного сохранения: {repeated}")

        available_news = await crud.get_available_news(
            session, user_id=1
        )

        print(f"\nДоступно новостей: {len(available_news)}\n")

        for item in available_news:
            print(item.id, item.published, item.title)
            # ////////
        print("\n--- Проверка фильтрации новостей ---")

        test_news = await crud.get_available_news(session, user_id=2)

        common_links = {item.link for item in test_news}

        selected = next(
            item for item in available_news
            if item.link in common_links
        )

        news_item = NewsItem.model_validate(
            selected, from_attributes=True
        )

        print(f"Отправляем Кириллу новость: {selected.title}")

        await crud.save_message(
            session,
            user_id=1,
            role="assistant",
            content="Смотри, какую новость нашла!",
            news=news_item,
            commit=False,
        )

        await session.flush()

        kirill_news = await crud.get_available_news(
            session, user_id=1
        )

        test_news = await crud.get_available_news(
            session, user_id=2
        )

        print(
            "Новость доступна Кириллу:",
            selected.link in {item.link for item in kirill_news},
        )

        print(
            "Новость доступна test:",
            selected.link in {item.link for item in test_news},
        )

        await session.rollback()

        print("Тестовое сообщение отменено")


if __name__ == "__main__":
    asyncio.run(main())