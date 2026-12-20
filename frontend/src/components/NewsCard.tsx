import type { NewsItem } from "../types";

type NewsCardProps = {
  news: NewsItem;
};

function NewsCard({ news }: NewsCardProps) {
  return (
    <a
      href={news.link}
      target="_blank"
      rel="noopener noreferrer"
      className="flex items-center gap-3 rounded-2xl border border-black/10 bg-white/40 p-3 transition hover:bg-white/70"
    >
      <div className="min-w-0 flex-1">
        <p className="line-clamp-2 text-sm font-medium text-neutral-900">
          {news.title}
        </p>

        <p className="mt-1 text-xs text-neutral-500">
          Piter.TV ·{" "}
          {new Date(news.published).toLocaleDateString("ru-RU", {
            day: "numeric",
            month: "long",
            timeZone: "Europe/Moscow",
          })}
        </p>
      </div>

      {news.image && (
        <img
          src={news.image}
          alt=""
          className="h-16 w-24 rounded-xl object-cover"
        />
      )}

      <span className="text-xl">↗</span>
    </a>
  );
}

export default NewsCard;
