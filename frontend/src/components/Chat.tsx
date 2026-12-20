import { useEffect, useRef } from "react";
import type { ChatMessage } from "../types";
import Message from "./Message";

type ChatProps = {
  messages: ChatMessage[];
  isLoading: boolean;
  isTyping: boolean;
  error: string | null;
  bubbleColor: string;
};

function Chat({
  messages,
  isLoading,
  isTyping,
  error,
  bubbleColor,
}: ChatProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, isTyping, error]);

  return (
    <main className="flex min-h-0 flex-1 flex-col gap-5 overflow-y-auto p-3 md:gap-6 md:p-6">
      {isLoading && (
        <p className="text-center text-sm text-gray-500">
          Загружаем переписку...
        </p>
      )}

      {messages.map((message) => (
        <Message key={message.id} message={message} bubbleColor={bubbleColor} />
      ))}

      {isTyping && (
        <div
          className="flex w-fit items-center gap-1.5 rounded-3xl px-5 py-4"
          style={{ backgroundColor: bubbleColor }}
          role="status"
          aria-label="Лиза печатает"
        >
          <span className="h-2 w-2 animate-bounce rounded-full bg-neutral-500" />
          <span className="h-2 w-2 animate-bounce rounded-full bg-neutral-500 [animation-delay:150ms]" />
          <span className="h-2 w-2 animate-bounce rounded-full bg-neutral-500 [animation-delay:300ms]" />
        </div>
      )}

      {error && (
        <p className="rounded-2xl bg-red-100 px-4 py-3 text-sm text-red-700">
          {error}
        </p>
      )}

      <div ref={messagesEndRef} />
    </main>
  );
}

export default Chat;
