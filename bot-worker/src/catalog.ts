export interface StarsPack {
  id: string;
  credits: number;
  stars: number;
  labelEn: string;
  labelRu: string;
  descEn: string;
  descRu: string;
}

export const STARS_PACKS: readonly StarsPack[] = [
  {
    id: "starter_25",
    credits: 25,
    stars: 150,
    labelEn: "Starter · 25 HD exports",
    labelRu: "Старт · 25 HD-экспортов",
    descEn: "25 clean HD photo renders or up to 5 short videos (≤15s). Credits never expire.",
    descRu: "25 чистых HD-фото или до 5 коротких видео (≤15с). Кредиты не сгорают.",
  },
  {
    id: "creator_100",
    credits: 100,
    stars: 490,
    labelEn: "Creator · 100 HD exports",
    labelRu: "Креатор · 100 HD-экспортов",
    descEn: "100 HD photos or up to 20 short clips with priority processing.",
    descRu: "100 HD-фото или до 20 коротких видео с приоритетной обработкой.",
  },
  {
    id: "studio_300",
    credits: 300,
    stars: 1290,
    labelEn: "Studio · 300 HD exports",
    labelRu: "Студия · 300 HD-экспортов",
    descEn: "300 HD photos or 60 short clips for agencies and 3D teams.",
    descRu: "300 HD-фото или 60 коротких видео для агентств и 3D-команд.",
  },
] as const;

export const PRESET_IDS = [
  "iphone14_day",
  "pixel8_walk",
  "night_corridor",
  "messenger_2x",
  "old_android",
  "subtle_raw",
] as const;

export function getPack(packId: string): StarsPack | undefined {
  return STARS_PACKS.find((p) => p.id === packId);
}
