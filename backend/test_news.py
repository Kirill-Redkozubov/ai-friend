import asyncio

from app.news import get_news


async def main():
    news = await get_news(5)

    for item in news:
        print(item.model_dump_json(indent=4))


if __name__ == "__main__":
    asyncio.run(main())