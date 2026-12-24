import CharacterPanel from "./CharacterPanel";
import Chat from "./Chat";
import MessageInput from "./MessageInput";
import SettingsModal from "./SettingsModal";
import { useState, useEffect } from "react";
import { SlidersHorizontal } from "lucide-react";
import { getMessages, getMood, sendMessage, resumeChat } from "../api";
import type { ChatMessage, MoodResponse, User } from "../types";
import { moods } from "../moods";

type ChatPageProps = {
  user: User;
  onLogout: () => void;
};

function ChatPage({ user, onLogout }: ChatPageProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isTyping, setIsTyping] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [mood, setMood] = useState<MoodResponse>({
    mood: "calm",
    reason: "",
  });
  const theme = moods[mood.mood];
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  useEffect(() => {
    let cancelled = false;

    async function loadData() {
      try {
        const [messages, mood] = await Promise.all([getMessages(), getMood()]);

        if (cancelled) return;

        setMessages(messages);
        setMood(mood);
        setIsLoading(false);
      } catch (error) {
        console.error(error);

        if (!cancelled) {
          setError("Не удалось загрузить данные чата");
          setIsLoading(false);
        }

        return;
      }

      try {
        setIsTyping(true);

        const message = await resumeChat();

        if (cancelled) return;

        if (message) {
          setMessages((prev) => [...prev, message]);
        }

        const updatedMood = await getMood();

        if (!cancelled) {
          setMood(updatedMood);
        }
      } catch (error) {
        console.error(error);

        if (!cancelled) {
          setError("Не удалось обновить состояние Лизы");
        }
      } finally {
        if (!cancelled) {
          setIsTyping(false);
        }
      }
    }

    loadData();

    return () => {
      cancelled = true;
    };
  }, []);

  async function handleSendMessage(text: string) {
    const userMessage: ChatMessage = {
      id: Date.now(),
      text,
      role: "user",
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);
    setError(null);

    try {
      const response = await sendMessage(text);

      setMessages((prev) => [...prev, response.message]);
      setMood(response.mood);
    } catch (error) {
      console.error(error);
      setError("Не удалось получить ответ от Лизы");
    } finally {
      setIsTyping(false);
    }
  }

  return (
    <div
      className="flex h-dvh flex-col gap-2 p-2 transition-colors duration-500 md:flex-row"
      style={{ backgroundColor: theme.background }}
    >
      <CharacterPanel mood={mood.mood} reason={mood.reason} />

      <div className="flex min-h-0 min-w-0 flex-1 flex-col">
        <div className="flex justify-end px-3 pt-2">
          <button
            onClick={() => setIsSettingsOpen(true)}
            aria-label="Настройки общения"
            className="flex size-12 cursor-pointer items-center justify-center rounded-xl bg-[#802039] text-white transition-colors hover:bg-[#68192e]"
          >
            <SlidersHorizontal size={26} strokeWidth={1.8} />
          </button>
        </div>

        {isSettingsOpen && (
          <SettingsModal
            username={user.username}
            onClose={() => setIsSettingsOpen(false)}
            onLogout={onLogout}
          />
        )}

        <Chat
          messages={messages}
          isLoading={isLoading}
          isTyping={isTyping}
          error={error}
          bubbleColor={theme.bubble}
        />

        <MessageInput
          onSend={handleSendMessage}
          disabled={isTyping || isLoading}
        />
      </div>
    </div>
  );
}

export default ChatPage;
