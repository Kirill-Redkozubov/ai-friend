export type NewsItem = {
  title: string;
  summary: string;
  link: string;
  image: string | null;
  published: string;
};

export type ChatMessage = {
  id: number;
  text: string;
  news?: NewsItem | null;
  role: "user" | "assistant";
};

export type Mood = "happy" | "sad" | "angry" | "calm";

export type MoodResponse = {
  mood: Mood;
  reason: string;
};

export type ChatResponse = {
  message: ChatMessage;
  mood: MoodResponse;
};

export type Preferences = {
  response_length: "short" | "normal" | "long";
  initiative: "low" | "medium" | "high";
  allow_profanity: boolean;
  allow_emoji: boolean;
};

export type User = {
  id: number;
  username: string;
  messages_used: number;
};

export type UserCredentials = {
  username: string;
  password: string;
};
