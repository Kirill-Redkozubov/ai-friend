import type { Mood } from "./types";

type MoodConfig = {
  label: string;
  image: string;
  background: string;
  bubble: string;
  indicator: string;
};

export const moods: Record<Mood, MoodConfig> = {
  happy: {
    label: "Радостная",
    image: "/images/happy.webp",
    background: "#FCF1E8",
    bubble: "#FBE6D9",
    indicator: "#EF8246",
  },

  sad: {
    label: "Грустная",
    image: "/images/sad.webp",
    background: "#E8EDF2",
    bubble: "#DDE6EE",
    indicator: "#83AACA",
  },

  angry: {
    label: "Злая",
    image: "/images/angry.webp",
    background: "#F8EBE6",
    bubble: "#F7E1DA",
    indicator: "#C74C3B",
  },

  calm: {
    label: "Спокойная",
    image: "/images/calm.webp",
    background: "#F0F1EA",
    bubble: "#E6E9DD",
    indicator: "#91B66F",
  },
};
