import { MapPin, SlidersHorizontal } from "lucide-react";
import { moods } from "../moods";
import type { Mood } from "../types";

type CharacterPanelProps = {
  mood: Mood;
  reason: string;
  onOpenSettings?: () => void;
};

function CharacterPanel({ mood, reason, onOpenSettings }: CharacterPanelProps) {
  const theme = moods[mood];

  return (
    <aside className="relative h-40 shrink-0 overflow-hidden rounded-3xl bg-gray-800 md:h-full md:w-[40%]">
      {Object.values(moods).map((item) => (
        <img
          key={item.image}
          src={item.image}
          alt=""
          className={`absolute inset-0 h-full w-full object-cover object-[50%_35%] transition-opacity duration-500 ${
            item.image === theme.image ? "opacity-100" : "opacity-0"
          }`}
        />
      ))}

      <div className="absolute inset-0 bg-linear-to-b from-black/40 via-transparent to-black/65" />

      <div className="relative flex h-full flex-col justify-between p-4 text-white md:p-8">
        <div>
          <h1 className="text-2xl font-bold md:text-4xl">Лиза</h1>

          <div className="mt-1 flex items-center gap-1.5 text-sm md:text-base">
            <MapPin size={17} />
            <span>Санкт-Петербург</span>
          </div>
        </div>

        <div>
          <div className="inline-flex items-center gap-2 rounded-full bg-white/25 px-4 py-2 backdrop-blur-md">
            <span
              className="h-3 w-3 rounded-full transition-colors duration-500"
              style={{ backgroundColor: theme.indicator }}
            />

            <span className="text-sm font-medium md:text-lg">
              {theme.label}
            </span>
          </div>

          <p className="mt-2 line-clamp-2 text-sm font-medium md:mt-3 md:text-xl">
            {reason}
          </p>
        </div>
      </div>

      {onOpenSettings && (
        <button
          onClick={onOpenSettings}
          aria-label="Настройки общения"
          className="absolute top-3 right-3 flex size-11 cursor-pointer items-center justify-center rounded-full bg-black/25 text-white backdrop-blur-md transition-colors hover:bg-black/40 md:top-6 md:right-6"
        >
          <SlidersHorizontal size={21} strokeWidth={1.7} />
        </button>
      )}
    </aside>
  );
}

export default CharacterPanel;
