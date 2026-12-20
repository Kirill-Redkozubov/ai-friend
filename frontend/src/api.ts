import type {
  ChatMessage,
  ChatResponse,
  MoodResponse,
  Preferences,
} from "./types";

const API_URL = "http://10.151.16.167:8001";

export async function getMessages(): Promise<ChatMessage[]> {
  const response = await fetch(`${API_URL}/messages`);

  if (!response.ok) {
    throw new Error("Не удалось загрузить историю сообщений");
  }

  return response.json();
}

export async function sendMessage(text: string): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  });

  if (!response.ok) {
    throw new Error("Не удалось получить ответ от Лизы");
  }

  return response.json();
}

export async function getMood(): Promise<MoodResponse> {
  const response = await fetch(`${API_URL}/mood`);

  if (!response.ok) {
    throw new Error("Не удалось загрузить настроение");
  }

  return response.json();
}

export async function resumeChat(): Promise<ChatMessage | null> {
  const response = await fetch(`${API_URL}/chat/resume`, {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Не удалось обновить состояние Лизы");
  }

  return response.json();
}

export async function getPreferences(): Promise<Preferences> {
  const response = await fetch(`${API_URL}/preferences`);

  if (!response.ok) {
    throw new Error("Не удалось загрузить настройки");
  }

  return response.json();
}

export async function updatePreferences(
  preferences: Preferences | null,
): Promise<Preferences> {
  const response = await fetch(`${API_URL}/preferences`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(preferences),
  });

  if (!response.ok) {
    throw new Error("Не удалось сохранить настройки");
  }

  return response.json();
}
