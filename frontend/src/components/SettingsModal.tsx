import { useEffect, useRef, useState } from "react";
import {
  X,
  RotateCcw,
  MessageSquare,
  Smile,
  LogOut,
  UserRound,
} from "lucide-react";

import { getPreferences, updatePreferences, logout } from "../api";
import type { Preferences } from "../types";
import Toggle from "./Toggle";
import SegmentedControl from "./SegmentedControl";

const responseLengths = [
  { value: "short", label: "Короткие" },
  { value: "normal", label: "Средние" },
  { value: "long", label: "Длинные" },
] as const;

const initiatives = [
  { value: "low", label: "Низкая" },
  { value: "medium", label: "Средняя" },
  { value: "high", label: "Высокая" },
] as const;

type SettingsModalProps = {
  username: string;
  onClose: () => void;
  onLogout: () => void;
};

function SettingsModal({ username, onClose, onLogout }: SettingsModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  const [preferences, setPreferences] = useState<Preferences | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  useEffect(() => {
    const dialog = dialogRef.current;

    dialog?.showModal();

    return () => {
      dialog?.close();
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    async function loadPreferences() {
      try {
        const data = await getPreferences();

        if (!cancelled) {
          setPreferences(data);
        }
      } catch {
        if (!cancelled) {
          setError("Не удалось загрузить настройки");
        }
      }
    }

    loadPreferences();

    return () => {
      cancelled = true;
    };
  }, []);

  async function handleSave(data: Preferences | null) {
    setIsSaving(true);
    setError(null);

    try {
      const updated = await updatePreferences(data);

      setPreferences(updated);

      if (data !== null) {
        onClose();
      }
    } catch {
      setError("Не удалось сохранить настройки");
    } finally {
      setIsSaving(false);
    }
  }

  async function handleLogout() {
    setIsLoggingOut(true);
    setError(null);

    try {
      await logout();
      onLogout();
    } catch {
      setError("Не удалось выйти из аккаунта");
    } finally {
      setIsLoggingOut(false);
    }
  }

  return (
    <dialog
      ref={dialogRef}
      onCancel={onClose}
      aria-labelledby="settings-title"
      className="fixed inset-0 m-auto max-h-[90dvh] w-[94%] max-w-md overflow-y-auto rounded-[28px] bg-[#faf9f7] p-5 text-neutral-900 shadow-2xl backdrop:bg-slate-900/25 backdrop:backdrop-blur-sm md:inset-auto md:top-20 md:right-5 md:m-0 md:max-h-[calc(100dvh-6rem)] md:p-6"
    >
      <div className="mb-6 flex items-center justify-between">
        <h2 id="settings-title" className="text-xl font-bold">
          Настройки общения
        </h2>

        <button
          onClick={onClose}
          aria-label="Закрыть"
          className="flex size-8 cursor-pointer items-center justify-center rounded-full bg-gray-200/70 text-neutral-500 hover:bg-gray-200"
        >
          <X size={18} />
        </button>
      </div>

      {error && <p className="mb-4 text-red-600">{error}</p>}

      {!preferences && !error && <p>Загрузка...</p>}

      {preferences && (
        <fieldset disabled={isSaving || isLoggingOut} className="space-y-5">
          <SegmentedControl
            label="Длина ответов"
            options={responseLengths}
            value={preferences.response_length}
            onChange={(value) =>
              setPreferences({
                ...preferences,
                response_length: value,
              })
            }
          />

          <SegmentedControl
            label="Инициативность"
            options={initiatives}
            value={preferences.initiative}
            onChange={(value) =>
              setPreferences({
                ...preferences,
                initiative: value,
              })
            }
          />

          <div className="space-y-4 border-y border-black/10 py-5">
            <Toggle
              label="Разрешить мат"
              icon={<MessageSquare size={23} strokeWidth={1.7} />}
              checked={preferences.allow_profanity}
              onChange={(value) =>
                setPreferences({
                  ...preferences,
                  allow_profanity: value,
                })
              }
            />

            <Toggle
              label="Использовать эмодзи"
              icon={<Smile size={23} strokeWidth={1.7} />}
              checked={preferences.allow_emoji}
              onChange={(value) =>
                setPreferences({
                  ...preferences,
                  allow_emoji: value,
                })
              }
            />
          </div>

          <div className="flex items-center justify-between">
            <button
              onClick={() => handleSave(null)}
              className="flex cursor-pointer items-center gap-2 text-neutral-500 transition-colors hover:text-black"
            >
              <RotateCcw size={20} />
              Сбросить
            </button>

            <button
              onClick={() => handleSave(preferences)}
              className="cursor-pointer rounded-2xl bg-[#802039] px-5 py-3 font-medium text-white transition-colors hover:bg-[#68192e] disabled:opacity-50"
            >
              {isSaving ? "Сохранение..." : "Сохранить"}
            </button>
          </div>
        </fieldset>
      )}

      <div className="mt-5 flex items-center justify-between gap-4 border-t border-black/10 pt-5">
        <div className="flex min-w-0 items-center gap-2 text-neutral-600">
          <UserRound size={20} className="shrink-0" />
          <span className="truncate">{username}</span>
        </div>

        <button
          onClick={handleLogout}
          disabled={isLoggingOut || isSaving}
          className="flex shrink-0 cursor-pointer items-center gap-2 text-[#802039] transition-colors hover:text-[#68192e] disabled:opacity-50"
        >
          <LogOut size={20} />
          {isLoggingOut ? "Выход..." : "Выйти"}
        </button>
      </div>
    </dialog>
  );
}

export default SettingsModal;
