import { useState } from "react";
import type { SubmitEvent } from "react";
import { ArrowRight } from "lucide-react";

type MessageInputProps = {
  onSend: (text: string) => Promise<void>;
  disabled: boolean;
};

function MessageInput({ onSend, disabled }: MessageInputProps) {
  const [text, setText] = useState("");

  const trimmedText = text.trim();
  const canSend = !disabled && trimmedText.length > 0;

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!canSend) return;

    onSend(trimmedText);
    setText("");
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-center gap-3 p-3 md:p-6"
    >
      <input
        type="text"
        placeholder="Напишите Лизе..."
        aria-label="Сообщение Лизе"
        value={text}
        maxLength={4000}
        onChange={(event) => setText(event.target.value)}
        className="h-14 min-w-0 flex-1 rounded-full border border-black/15 bg-white/40 px-5 text-base text-neutral-900 outline-none transition-colors placeholder:text-neutral-500 focus:border-[#81233D]/60 md:text-lg"
      />

      <button
        type="submit"
        disabled={!canSend}
        aria-label="Отправить сообщение"
        className="flex h-14 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-full bg-[#81233D] px-5 font-medium text-white transition-colors hover:bg-[#681B31] disabled:cursor-not-allowed disabled:opacity-60 md:px-6 md:text-lg"
      >
        <span className="hidden md:inline">Отправить</span>

        <ArrowRight size={22} />
      </button>
    </form>
  );
}

export default MessageInput;
