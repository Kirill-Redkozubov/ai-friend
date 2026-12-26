import { useEffect, useState } from "react";
import AuthForm from "./components/AuthForm";
import CharacterPanel from "./components/CharacterPanel";
import ChatPage from "./components/ChatPage";
import { getMe } from "./api";
import type { User } from "./types";
import { moods } from "./moods";

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    function handleUnauthorized() {
      setUser(null);
      setError("Не удалось подключиться к серверу");
    }

    window.addEventListener("unauthorized", handleUnauthorized);

    async function checkAuth() {
      try {
        const currentUser = await getMe();

        if (!cancelled) {
          setUser(currentUser);
        }
      } catch {
        if (!cancelled) {
          setError("Не удалось подключиться к серверу");
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false);
        }
      }
    }

    checkAuth();

    return () => {
      cancelled = true;
      window.removeEventListener("unauthorized", handleUnauthorized);
    };
  }, []);

  if (isLoading) {
    return (
      <div
        className="flex h-dvh items-center justify-center text-neutral-500"
        style={{ backgroundColor: moods.calm.background }}
      >
        Загрузка...
      </div>
    );
  }

  if (error) {
    return (
      <div
        className="flex h-dvh flex-col items-center justify-center gap-4"
        style={{ backgroundColor: moods.calm.background }}
      >
        <p className="text-neutral-700">{error}</p>

        <button
          onClick={() => window.location.reload()}
          className="cursor-pointer rounded-2xl bg-[#802039] px-5 py-3 text-white hover:bg-[#68192e]"
        >
          Попробовать снова
        </button>
      </div>
    );
  }

  if (!user) {
    return (
      <div
        className="flex h-dvh flex-col gap-2 p-2 md:flex-row"
        style={{ backgroundColor: moods.calm.background }}
      >
        <CharacterPanel mood="calm" reason="Давай знакомиться" />

        <AuthForm onSuccess={setUser} />
      </div>
    );
  }

  return <ChatPage user={user} onLogout={() => setUser(null)} />;
}

export default App;
