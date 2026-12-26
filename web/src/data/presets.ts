export interface ClientPresetParams {
  iso: number;
  vignette: number;
  noise: number;
  blurPx: number;
  sharpen: number;
  floorLift: number;
  sat: number;
  warmth: number;
  caPx: number;
  jpegQ: number;
  recompress: number;
}

export interface PresetMeta {
  id: string;
  slug: string;
  iso: number;
  shutter: string;
  recompressPasses: number;
  jpegQuality: number;
  en: {
    name: string;
    short: string;
    desc: string;
    bestFor: string;
    notes: string[];
  };
  ru: {
    name: string;
    short: string;
    desc: string;
    bestFor: string;
    notes: string[];
  };
  client: ClientPresetParams;
}

export const PRESETS: PresetMeta[] = [
  {
    id: 'iphone14_day',
    slug: 'iphone14-day',
    iso: 64,
    shutter: '1/830s',
    recompressPasses: 1,
    jpegQuality: 90,
    en: {
      name: 'iPhone 14 Pro Daylight',
      short: 'Flagship daylight',
      desc: 'Calibrated against real iPhone 14 Pro footage: subtle barrel distortion, ~1.3px edge transitions, delicate bloom, gentle shot noise, and balanced highlight roll-off.',
      bestFor: 'Outdoor scenes, architectural visualization, product daylight shots, UGC lifestyle frames.',
      notes: ['Subtle 0.3 EV lens vignette', 'Controlled edge halo (no digital grit)', 'Balanced highlights without clipped neon'],
    },
    ru: {
      name: 'iPhone 14 Pro — Дневной',
      short: 'Флагманский день',
      desc: 'Откалиброван по реальным кадрам iPhone 14 Pro: мягкая дисторсия, переходы границ ~1.3 px, деликатный блум, естественный шум и аккуратная работа со светами.',
      bestFor: 'Улица, архитектурная визуализация, дневные продуктовые кадры, UGC-креативы.',
      notes: ['Мягкое виньетирование 0.3 EV', 'Тонкий контролируемый ореол резкости', 'Естественные света без неонового пластика'],
    },
    client: { iso: 64, vignette: 0.22, noise: 3.5, blurPx: 0.3, sharpen: 0.38, floorLift: 3, sat: 1.02, warmth: 1, caPx: 0.5, jpegQ: 0.89, recompress: 1 },
  },
  {
    id: 'pixel8_walk',
    slug: 'pixel8-walk',
    iso: 125,
    shutter: '1/200s',
    recompressPasses: 1,
    jpegQuality: 89,
    en: {
      name: 'Pixel 8 Handheld',
      short: 'Natural handheld',
      desc: 'Modeled after real Pixel 8 1080p walking video: slightly softer ~1.8px edge width, cooler sky-lit shadows, restrained saturation, and minimal sharpening overshoot.',
      bestFor: 'Walking POV clips, realistic interiors, editorial stills, removing oversharpened AI halos.',
      notes: ['Restrained saturation (0.96x)', 'Cooler shadow balance', 'Natural softer micro-contrast'],
    },
    ru: {
      name: 'Pixel 8 — С рук',
      short: 'Естественная съёмка',
      desc: 'По замерам реального видео с Pixel 8 (1080p): чуть более мягкие края (~1.8 px), прохладные тени, сдержанная насыщенность и минимум перешарпа.',
      bestFor: 'POV-кадры, спокойные интерьеры, редакционные снимки, снятие лишнего AI-шарпа.',
      notes: ['Сдержанная насыщенность (0.96×)', 'Более прохладные тени', 'Мягкий живой микроконтраст'],
    },
    client: { iso: 125, vignette: 0.26, noise: 5.0, blurPx: 0.55, sharpen: 0.22, floorLift: 4, sat: 0.94, warmth: -2, caPx: 0.7, jpegQ: 0.88, recompress: 1 },
  },
  {
    id: 'night_corridor',
    slug: 'night-corridor',
    iso: 1600,
    shutter: '1/50s',
    recompressPasses: 1,
    jpegQuality: 85,
    en: {
      name: 'Dim Corridor / Night ISO',
      short: 'Low-light ISO 1600',
      desc: 'True low-light smartphone signature: lifted matte black floor (~10/255), visible ISO 1600 shot noise, chroma NR smoothing, stronger shadow lift, and deeper vignette.',
      bestFor: 'Dark hallways, evening rooms, moody interiors, Blender night scenes.',
      notes: ['Matte lifted black pedestal (~10/255)', 'Visible luminance + subtle chroma noise', 'Stronger shadow visibility without studio fill'],
    },
    ru: {
      name: 'Тёмный коридор / Высокий ISO',
      short: 'Ночь / ISO 1600',
      desc: 'Настоящий характер ночного телефона: приподнятый матовый чёрный (~10/255), живой шум ISO 1600, лёгкое мыло шумодава и более плотная виньетка.',
      bestFor: 'Подъезды, вечерние комнаты, атмосферные интерьеры, ночные рендеры Blender.',
      notes: ['Приподнятая точка чёрного (~10/255)', 'Живое зерно яркости и тени', 'Мягкое вытягивание теней без студийного света'],
    },
    client: { iso: 1600, vignette: 0.42, noise: 11.5, blurPx: 0.7, sharpen: 0.28, floorLift: 11, sat: 0.88, warmth: -1, caPx: 0.8, jpegQ: 0.84, recompress: 1 },
  },
  {
    id: 'messenger_2x',
    slug: 'messenger-2x',
    iso: 200,
    shutter: '1/165s',
    recompressPasses: 3,
    jpegQuality: 76,
    en: {
      name: 'Messenger Forwarded 2x',
      short: 'Shared on Telegram',
      desc: 'Authentic casual share look: subtle phone optics paired with multi-pass lossy JPEG 4:2:0 re-encoding that dissolves sterile CGI gradients and glossy AI skin.',
      bestFor: 'Casual social posts, documentary mood, breaking plastic gradients in AI visuals.',
      notes: ['Triple-pass lossy JPEG compression', 'Softened chroma edges', 'Matte realistic black floor'],
    },
    ru: {
      name: 'Переслано в мессенджере ×2',
      short: 'Сжатие Telegram',
      desc: 'Эффект снимка, который пару раз переслали в Telegram/WhatsApp: естественная оптика и многопроходное сжатие JPEG, ломающее стерильный глянец AI и CGI.',
      bestFor: 'Соцсети, документальная подача, снятие пластиковых градиентов.',
      notes: ['Трёхпроходное пережатие JPEG', 'Мягкие цветовые границы', 'Естественная матовость теней'],
    },
    client: { iso: 200, vignette: 0.28, noise: 6.5, blurPx: 0.65, sharpen: 0.34, floorLift: 5, sat: 0.93, warmth: 0, caPx: 0.7, jpegQ: 0.66, recompress: 3 },
  },
  {
    id: 'old_android',
    slug: 'old-android',
    iso: 400,
    shutter: '1/80s',
    recompressPasses: 2,
    jpegQuality: 74,
    en: {
      name: '2014 Budget Android',
      short: 'Retro 2010s phone',
      desc: 'Stronger corner chromatic aberration, pronounced vignette, crunchier oversharpened halos, heavier grain, and compressed 2010s mobile dynamic range.',
      bestFor: 'Retro aesthetics, found-footage concepts, nostalgic 2010s scenes.',
      notes: ['Pronounced corner CA & vignette', 'Noticeable edge sharpening halo', 'Heavier 2010s JPEG texture'],
    },
    ru: {
      name: 'Бюджетный Android 2014',
      short: 'Ретро-смартфон',
      desc: 'Заметные хроматические аберрации, выраженная виньетка, жёстковатый шарп, крупное зерно и узкий динамический диапазон телефона середины 2010-х.',
      bestFor: 'Ретро-эстетика, ностальгические сцены 2010-х, стилизованные ролики.',
      notes: ['Заметные CA и виньетка по углам', 'Характерный ореол перешарпа', 'Плотная текстура JPEG прошлых лет'],
    },
    client: { iso: 400, vignette: 0.48, noise: 13.0, blurPx: 0.85, sharpen: 0.62, floorLift: 13, sat: 0.84, warmth: 3, caPx: 1.8, jpegQ: 0.62, recompress: 2 },
  },
  {
    id: 'subtle_raw',
    slug: 'subtle-raw',
    iso: 50,
    shutter: '1/1000s',
    recompressPasses: 1,
    jpegQuality: 94,
    en: {
      name: 'Subtle Raw Realism',
      short: 'Clean CGI finish',
      desc: 'Minimal optical finishing touch for high-res Blender/Unreal renders and editorial product shots — softens sterile mathematical perfection without adding heavy grain.',
      bestFor: 'Portfolio renders, commercial product photography, clean subtle realism.',
      notes: ['Ultra-light lens falloff (0.18 EV)', 'Fine barely-there filmic grain', 'Preserves crisp detail & true colors'],
    },
    ru: {
      name: 'Деликатный Raw-реализм',
      short: 'Чистый финиш CGI',
      desc: 'Минимальная оптическая доводка для Blender/Unreal-рендеров и аккуратной предметки: убирает стерильную математическую идеальность, сохраняя чистоту и цвет.',
      bestFor: 'Портфолио-рендеры, коммерческая предметка, тонкая финальная полировка.',
      notes: ['Очень мягкое виньетирование (0.18 EV)', 'Деликатное мелкое зерно', 'Сохраняет высокую резкость и цвет'],
    },
    client: { iso: 50, vignette: 0.14, noise: 2.0, blurPx: 0.15, sharpen: 0.16, floorLift: 2, sat: 0.98, warmth: 0, caPx: 0.25, jpegQ: 0.94, recompress: 1 },
  },
];

export function getPresetBySlug(slug: string): PresetMeta | undefined {
  return PRESETS.find((p) => p.slug === slug);
}
