import { useState } from "react";
import type { SubmitEvent } from "react";

type MessageInputProps = {
  onSend: (text: string) => void;
};

function MessageInput({ onSend }: MessageInputProps) {
  const [text, setText] = useState("");

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!text.trim()) return;

    onSend(text.trim());
    setText("");
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex gap-3 border-t border-gray-200 bg-white p-4"
    >
      <input
        type="text"
        placeholder="Написать Лизе..."
        value={text}
        onChange={(event) => setText(event.target.value)}
        className="min-w-0 flex-1 rounded-xl border border-gray-300 px-4 py-3 outline-none focus:border-violet-500"
      />

      <button
        type="submit"
        disabled={!text.trim()}
        className="rounded-xl bg-violet-600 px-5 py-3 text-white hover:bg-violet-700 disabled:opacity-50"
      >
        Отправить
      </button>
    </form>
  );
}

export default MessageInput;
