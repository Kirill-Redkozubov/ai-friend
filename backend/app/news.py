from email.utils import parsedate_to_datetime

import feedparser
import httpx

from app.schemas import NewsItem


RSS_URL = "https://piter.tv/rss/"


async def get_news(limit: int = 20) -> list[NewsItem]:
    async with httpx.AsyncClient(follow_redirects=True) as client:
        response = await client.get(RSS_URL)
        response.raise_for_status()

    feed = feedparser.parse(response.content)

    news = []

    for entry in feed.entries[:limit]:
        media = entry.get("media_content", [])

        news.append(
            NewsItem(
                title=entry.title,
                summary=entry.get("summary", ""),
                link=entry.link,
                image=media[0].get("url") if media else None,
                published=parsedate_to_datetime(entry.published),
            )
        )

    return news