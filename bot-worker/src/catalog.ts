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
    labelEn: "Studio · 300 credits",
    labelRu: "Студия · 300 кредитов",
    descEn: "Best for agencies: mix HD photos, short videos, TRELLIS.2 .GLB assets, or a full 3DGS room tour.",
    descRu: "Для агентств: комбинируйте HD-фото, видео, 3D .GLB (TRELLIS.2) или целый 3DGS-тур комнаты.",
  },
  {
    id: "img2glb_1",
    credits: 25,
    stars: 75,
    labelEn: "Photo → 3D .GLB (1 asset)",
    labelRu: "Фото → 3D .GLB (1 объект)",
    descEn: "25 credits for one PBR-textured .GLB mesh via Microsoft TRELLIS.2 (MIT).",
    descRu: "25 кредитов на 1 PBR-меш .GLB через Microsoft TRELLIS.2 (MIT).",
  },
  {
    id: "vid2tour_1",
    credits: 300,
    stars: 900,
    labelEn: "Video → 3DGS Tour (1 room)",
    labelRu: "Видео → 3DGS-тур (1 комната)",
    descEn: "300 credits for one walkable room tour URL (DA3 + gsplat + R2 + Spark viewer).",
    descRu: "300 кредитов на 1 готовый 3DGS-тур комнаты по ссылке (DA3 + gsplat + R2 + Spark).",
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
