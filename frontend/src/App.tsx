import Header from "./components/Header";
import Message from "./components/Message";
import type { ChatMessage } from "./types";
import MessageInput from "./components/MessageInput";
import { useState, useRef, useEffect } from "react";

const initialMessages: ChatMessage[] = [
  {
    id: 1,
    text: "Привет! Как прошло собеседование?",
    role: "assistant",
  },
  {
    id: 2,
    text: "Привет! Всё прошло отлично!",
    role: "user",
  },
  {
    id: 3,
    text: "Класс! А что спрашивали?",
    role: "assistant",
  },
];

function App() {
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  function handleSendMessage(text: string) {
    const newMessage: ChatMessage = {
      id: Date.now(),
      text: text,
      role: "user",
    };

    setMessages((prevMessages) => [...prevMessages, newMessage]);
  }

  return (
    <div className="flex h-dvh flex-col bg-white">
      <Header
        name="Лиза"
        city="Санкт-Петербург, Россия"
        mood="Радуется"
        moodReason="Аня нашла зал для выставки"
      />

      <main className="flex flex-1 flex-col gap-4 overflow-y-auto p-6">
        {messages.map((message) => (
          <Message key={message.id} text={message.text} role={message.role} />
        ))}

        <div ref={messagesEndRef} />
      </main>

      <MessageInput onSend={handleSendMessage} />
    </div>
  );
}

export default App;
