import type { Lang } from './site';

export const FAQ_ITEMS: Record<Lang, { q: string; a: string }[]> = {
  en: [
    {
      q: 'What makes RealPhone Lab different from a regular Instagram filter or LUT?',
      a: 'LUTs only shift colors. RealPhone Lab models the physical smartphone imaging chain: barrel distortion, lateral chromatic aberration, highlight bloom, ISO-scaled shot and read noise, luminance/chroma denoise smear, matte black-floor pedestal (~3–10/255), asymmetric edge-sharpening halos, and lossy JPEG/H.264 messenger re-encoding calibrated against real iPhone 14 Pro, Pixel 8, and 52 reference photos.',
    },
    {
      q: 'Do my photos leave my device when using the free browser studio?',
      a: 'No. Both the Realism Audit and the live before/after preset preview run 100% locally in your browser via HTML5 Canvas. Zero images are uploaded to our servers in the free web tool.',
    },
    {
      q: 'Is the Realism Score an AI-image detector?',
      a: 'No. It is a transparent technical ruler measuring brightness, shadow depth, Lab color cast, HSV saturation, Laplacian sharpness, and edge density against 52 real smartphone photos from the open-source Jiangnan dataset. It helps artists and creators fix sterile CGI lighting and colors.',
    },
    {
      q: 'How does the paid Python/Telegram pipeline differ from the browser studio?',
      a: 'The browser studio gives instant zero-upload previews and downloads. The full Python engine (`realphone`) adds exact self-guided luminance/chroma denoising, multi-scale bloom, true half-resolution chroma subsampling, linear EXR support for Blender, streaming MP4/MOV video processing with audio passthrough, and double H.264 messenger encoding.',
    },
    {
      q: 'Can I use the code commercially in my own studio or SaaS?',
      a: 'Yes. Code derived from `garycaogan/gary-hometown-3d` (`post/phone.py`, `review/tools/stats.py`, `realphone/`) is MIT-licensed with original copyright preserved. Documentation, textures, reference CSV statistics, and sample images are CC BY 4.0 requiring attribution to Gary 曹淦.',
    },
    {
      q: 'How do Telegram Stars credits and refunds work?',
      a: 'Credits never expire and have no recurring subscription. Every photo starts with a free audit and watermarked preview before you pay. If a paid HD or video job fails due to any processing error, the credit is refunded automatically via our idempotent SQLite ledger.',
    },
  ],
  ru: [
    {
      q: 'Чем RealPhone Lab отличается от обычных LUT и фильтров из Instagram?',
      a: 'LUT меняет только цвет. RealPhone Lab моделирует реальный тракт камеры смартфона: дисторсию, хроматические аберрации, блум в светах, шум матрицы и считывания по ISO, замыливание шумодава, приподнятый матовый чёрный (~3–10/255), тонкие ореолы резкости и многопроходное пережатие JPEG/H.264 — с калибровкой по iPhone 14 Pro, Pixel 8 и 52 реальным фото.',
    },
    {
      q: 'Уходят ли мои фото на сервер в бесплатной веб-студии?',
      a: 'Нет. И аудит реализма, и живой предпросмотр пресетов «до/после» работают на 100% локально в вашем браузере через HTML5 Canvas. Ни один файл не загружается на сервер.',
    },
    {
      q: 'Является ли «Индекс реализма» детектором AI-картинок?',
      a: 'Нет. Это прозрачная техническая линейка, сравнивающая яркость, тени, цветовой сдвиг Lab, насыщенность HSV, резкость и плотность контуров с 52 реальными снимками со смартфонов. Она помогает убрать стерильный CGI-вид и починить свет.',
    },
    {
      q: 'Чем полный Python/Telegram-пайплайн лучше браузерной студии?',
      a: 'Веб-студия даёт мгновенное приватное превью без очереди. Серверный Python-движок (`realphone`) добавляет точный self-guided шумодав яркости и цветности, многомасштабный блум, поддержку линейных EXR из Blender, обработку видео MP4/MOV со звуком и двойное пережатие H.264 «под мессенджер».',
    },
    {
      q: 'Можно ли использовать код коммерчески в студии или своём SaaS?',
      a: 'Да. Весь код (`post/phone.py`, `review/tools/stats.py`, `realphone/`, лончеры) распространяется под лицензией MIT с сохранением копирайта `Gary (曹淦)`. Документы, таблицы `photo_stats.csv` и демо-изображения — CC BY 4.0 с указанием авторства и ссылки на оригинал.',
    },
    {
      q: 'Как работают кредиты в Telegram Stars и возвраты?',
      a: 'Кредиты не сгорают и не привязаны к подписке. Перед оплатой всегда доступны бесплатный аудит и превью с водяным знаком. Если платная HD-задача или видео завершится ошибкой, кредит автоматически вернётся на баланс.',
    },
  ],
};

export const USE_CASES = [
  {
    slugEn: 'ugc-ads',
    slugRu: 'ugc-reklama',
    en: {
      title: 'Smartphone Realism for UGC Ads & Social Creatives',
      h1: 'Natural phone-camera look for UGC ad creatives',
      desc: 'Turn overly polished studio mockups and AI-generated product frames into authentic, scroll-stopping handheld visuals without leaving the browser.',
      intro: 'Audiences scroll past sterile glossy renders in under a second. Measured smartphone camera imperfections — restrained saturation, honest shadows, fine grain, and natural compression — immediately feel grounded and native to TikTok, Reels, Shorts, and Telegram feeds.',
      bullets: [
        'Test creatives in <0.5s with our free browser Realism Audit before spending ad budget',
        'Use `messenger_2x` for casual Telegram/WhatsApp-native product shots',
        'Use `pixel8_walk` for handheld POV stills and short clips (≤15s in HD)',
        'Always label creative assets transparently per ad-platform policies',
      ],
      preset: 'messenger-2x',
    },
    ru: {
      title: 'Реализм смартфона для UGC-рекламы и соцсетей',
      h1: 'Живой вид «снято на телефон» для UGC-креативов',
      desc: 'Превратите стерильные студийные макеты и AI-визуалы в естественные нативные кадры для Reels, Shorts, TikTok и Telegram прямо в браузере.',
      intro: 'Зрители пролистывают глянцевую синтетику за долю секунды. Реальная физика камеры смартфона — сдержанная насыщенность, мягкие тени, мелкое зерно и аккуратное сжатие — делает визуал органичным для живой ленты.',
      bullets: [
        'Проверьте креатив за <0.5 сек бесплатным аудитом перед запуском трафика',
        'Пресет `messenger_2x` — для нативных карточек и постов в Telegram',
        'Пресет `pixel8_walk` — для POV-кадров и коротких роликов (до 15 сек в HD)',
        'Соблюдайте прозрачную маркировку рекламы и креативных материалов на площадках',
      ],
      preset: 'messenger-2x',
    },
  },
  {
    slugEn: 'blender-3d',
    slugRu: 'blender-3d',
    en: {
      title: 'Blender & Unreal Post-Processing Like a Real Smartphone',
      h1: 'Realistic smartphone post-processing for Blender & 3D renders',
      desc: 'Finish linear EXR or SDR renders from Blender 5.2, Cycles, Unreal, and Godot with calibrated lens softness, shot noise, black-floor lift, and lighting metrics.',
      intro: 'Raw path-traced renders often look too clean and mathematically sharp even when geometry and shaders are accurate. RealPhone Lab originates directly from the open-source Blender 5.2 project `gary-hometown-3d`, where shadow ratios and phone optics drove the single largest realism jump across five iterations.',
      bullets: [
        'Run `realphone exr` or upstream `post/phone.py` directly on linear Rec.709 EXR frames',
        'Compare Cycles shadow contrast against the 52-photo Jiangnan light ruler before re-rendering',
        'Use `subtle_raw` for portfolio architecture and `night_corridor` for moody interiors',
        'Works natively on Windows 11 via cross-platform `bl.py` and `v2s.py` launchers',
      ],
      preset: 'subtle-raw',
    },
    ru: {
      title: 'Постобработка рендеров Blender и Unreal под реальный смартфон',
      h1: 'Реалистичный телефонный пост-процесс для Blender и 3D-рендеров',
      desc: 'Доведите линейные EXR и SDR-рендеры из Blender 5.2, Cycles, Unreal и Godot до живой картинки с помощью откалиброванной оптики, шума и линейки света.',
      intro: 'Даже идеальная геометрия и шейдеры в Cycles часто выглядят стерильно и «как мультик». RealPhone Lab вырос прямо из открытого проекта на Blender 5.2 (`gary-hometown-3d`), где правка теней по 52 реальным фото и телефонная постобработка дали главный скачок качества.',
      bullets: [
        'Запускайте `realphone exr` или оригинальный `post/phone.py` на линейных кадрах EXR',
        'Сверяйте контраст теней и Lab b* по линейке реальных фото до долгого рендера',
        '`subtle_raw` — для чистого архитектурного портфолио, `night_corridor` — для ночных интерьеров',
        'Работает на Windows 11 через кроссплатформенные лончеры `bl.py` и `v2s.py`',
      ],
      preset: 'subtle-raw',
    },
  },
  {
    slugEn: 'ai-video',
    slugRu: 'ai-video',
    en: {
      title: 'Natural Camera Texture for AI Video Clips (Kling, Sora, Veo)',
      h1: 'Give sterile AI video clips grounded handheld camera texture',
      desc: 'Remove plastic sheen from short 5–15s clips with consistent temporal ISO noise, light handheld feel, audio passthrough, and phone-encoder H.264 profiles.',
      intro: 'Modern video models generate convincing motion yet frequently deliver overly saturated mid-tones, razor-clean flat walls, and unnaturally high-bitrate digital crispness. Streaming those clips through a realistic smartphone encoder (`psy=0`, low refs, GOP 1s) immediately harmonizes fine texture.',
      bullets: [
        'CPU-only `realphone video` processes MP4/MOV/WebM clips up to 15s (1080p, `yuv420p`, `bt709`)',
        'Preserves original audio stream cleanly (and handles silent clips without errors)',
        'Deterministic temporal noise prevents flickering walls across frames',
        'Designed strictly for creative filmmaking, VFX, and stylized storytelling',
      ],
      preset: 'pixel8-walk',
    },
    ru: {
      title: 'Естественная текстура камеры для AI-видео (Kling, Sora, Veo)',
      h1: 'Уберите глянцевый «пластик» с коротких AI-видеороликов',
      desc: 'Добавьте согласованное по кадрам ISO-зерно, мягкость оптики и реальный профиль кодирования H.264 смартфона со сохранением звука.',
      intro: 'Современные видеомодели отлично строят движение, но часто выдают перенасыщенный цвет, идеально гладкие стены и чрезмерно цифровой битрейт. Потоковая обработка через реальный профиль кодера (`psy=0`, 1 референсный кадр, GOP 1с) возвращает кадрам целостную фактуру.',
      bullets: [
        'CPU-пайплайн `realphone video` обрабатывает MP4/MOV/WebM до 15 сек (1080p, `yuv420p`, `bt709`)',
        'Сохраняет оригинальный звук и корректно работает с немыми клипами',
        'Детерминированный шум без хаотичного мерцания на ровных стенах',
        'Строго для креативного кинопроизводства, VFX и сторителлинга',
      ],
      preset: 'pixel8-walk',
    },
  },
];

export const RULER_LABELS: Record<string, { en: string; ru: string }> = {
  doorway_backlight: { en: 'Dark interior → doorway', ru: 'Тёмный интерьер → проём' },
  indoor_hall: { en: 'Indoor hall / room', ru: 'Интерьер / комната' },
  indoor_kitchen: { en: 'Kitchen / side window', ru: 'Кухня / окно сбоку' },
  outdoor_yard: { en: 'Outdoor courtyard', ru: 'Улица / двор' },
  ground_closeup: { en: 'Ground close-up', ru: 'Крупный план земли' },
  foliage_backlight: { en: 'Backlit foliage / sky', ru: 'Листва / контровой свет' },
  facade: { en: 'Building facade', ru: 'Фасад здания' },
  wood_door: { en: 'Wood door / texture', ru: 'Дверь / фактура дерева' },
};
