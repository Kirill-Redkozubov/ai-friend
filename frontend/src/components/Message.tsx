import NewsCard from "./NewsCard";
import type { ChatMessage } from "../types";

type MessageProps = {
  message: ChatMessage;
  bubbleColor: string;
};

function Message({ message, bubbleColor }: MessageProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className="flex max-w-[85%] flex-col gap-2 md:max-w-[75%]">
        <div
          className={`rounded-2xl px-4 py-2.5 text-base leading-normal whitespace-normal wrap-anywhere transition-colors duration-500 md:text-lg ${
            isUser ? "bg-[#292929] text-white" : "text-neutral-900"
          }`}
          style={{
            backgroundColor: isUser ? undefined : bubbleColor,
          }}
        >
          {message.text}
        </div>

        {message.news && <NewsCard news={message.news} />}
      </div>
    </div>
  );
}

export default Message;
