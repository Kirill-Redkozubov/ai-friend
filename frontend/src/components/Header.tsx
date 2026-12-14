type HeaderProps = {
  name: string;
  city: string;
  mood: string;
  moodReason: string;
};

function Header({ name, city, mood, moodReason }: HeaderProps) {
  return (
    <header className="flex items-center justify-between border-b border-gray-200 bg-white px-6 py-4">
      <div>
        <h1 className="text-xl font-bold text-gray-900">{name}</h1>

        <p className="text-sm text-gray-500">{city}</p>

        <p className="mt-1 text-sm text-violet-600">
          {mood} — {moodReason}
        </p>
      </div>

      <button className="rounded-xl bg-violet-100 px-4 py-2 text-sm font-medium text-violet-700 hover:bg-violet-200">
        Стиль общения
      </button>
    </header>
  );
}

export default Header;
