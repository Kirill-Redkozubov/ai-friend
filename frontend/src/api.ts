import type {
  ChatMessage,
  ChatResponse,
  MoodResponse,
  Preferences,
  User,
  UserCredentials,
} from "./types";

// const API_URL = "http://10.151.16.167:8001";
const API_URL = import.meta.env.DEV
  ? `http://${window.location.hostname}:8001`
  : "/api";

async function apiFetch(path: string, options: RequestInit = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    credentials: "include",
  });

  if (response.status === 401 && !path.startsWith("/auth/")) {
    window.dispatchEvent(new Event("unauthorized"));
  }

  return response;
}

export async function getMessages(): Promise<ChatMessage[]> {
  const response = await apiFetch("/messages");

  if (!response.ok) {
    throw new Error("Не удалось загрузить историю сообщений");
  }

  return response.json();
}

export async function sendMessage(text: string): Promise<ChatResponse> {
  const response = await apiFetch("/chat", {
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
  const response = await apiFetch("/mood");

  if (!response.ok) {
    throw new Error("Не удалось загрузить настроение");
  }

  return response.json();
}

export async function resumeChat(): Promise<ChatMessage | null> {
  const response = await apiFetch("/chat/resume", {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Не удалось обновить состояние Лизы");
  }

  return response.json();
}

export async function getPreferences(): Promise<Preferences> {
  const response = await apiFetch("/preferences");

  if (!response.ok) {
    throw new Error("Не удалось загрузить настройки");
  }

  return response.json();
}

export async function updatePreferences(
  preferences: Preferences | null,
): Promise<Preferences> {
  const response = await apiFetch("/preferences", {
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

export async function getMe(): Promise<User | null> {
  const response = await apiFetch("/auth/me");

  if (response.status === 401) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Не удалось проверить авторизацию");
  }

  return response.json();
}

export async function register(credentials: UserCredentials): Promise<User> {
  const response = await apiFetch("/auth/register", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(credentials),
  });

  if (response.status === 409) {
    throw new Error("Логин уже занят");
  }

  if (response.status === 422) {
    throw new Error("Проверьте формат логина и пароля");
  }

  if (!response.ok) {
    throw new Error("Не удалось создать аккаунт");
  }

  return response.json();
}

export async function login(credentials: UserCredentials): Promise<User> {
  const response = await apiFetch("/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(credentials),
  });

  if (response.status === 401) {
    throw new Error("Неверный логин или пароль");
  }

  if (response.status === 422) {
    throw new Error("Проверьте формат логина и пароля");
  }

  if (!response.ok) {
    throw new Error("Не удалось войти в аккаунт");
  }

  return response.json();
}

export async function logout(): Promise<void> {
  const response = await apiFetch("/auth/logout", {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Не удалось выйти из аккаунта");
  }
}
