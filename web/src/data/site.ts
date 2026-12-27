export type Lang = 'en' | 'ru';

export const SITE_URL = (import.meta.env.SITE || 'https://realphone.r00m.ru').replace(/\/$/, '');
export const BRAND = 'RealPhone Lab';
export const GITHUB_FORK_URL = 'https://github.com/homgorn/gary-hometown-3d-example';
export const UPSTREAM_URL = 'https://github.com/garycaogan/gary-hometown-3d';
export const TG_BOT_URL = import.meta.env.PUBLIC_TG_BOT_URL || 'https://github.com/homgorn/gary-hometown-3d-example/tree/main/bot';

export const NAV_LINKS: Record<Lang, { label: string; href: string }[]> = {
  en: [
    { label: 'Studio', href: '/en/' },
    { label: 'Audit', href: '/en/tools/ai-photo-realism-audit/' },
    { label: 'Presets', href: '/en/presets/' },
    { label: '3D Viewer', href: '/en/showcase/3d-viewer/' },
    { label: 'Light Ruler', href: '/en/guides/real-photo-light-ruler/' },
    { label: 'Pricing', href: '/en/pricing/' },
  ],
  ru: [
    { label: 'Студия', href: '/ru/' },
    { label: 'Аудит', href: '/ru/tools/audit-realnosti-foto/' },
    { label: 'Пресеты', href: '/ru/presets/' },
    { label: '3D-тур', href: '/ru/showcase/3d-prosmotr/' },
    { label: 'Линейка', href: '/ru/guides/linejka-realnyh-foto/' },
    { label: 'Тарифы', href: '/ru/pricing/' },
  ],
};

export interface PricingTier {
  id: string;
  priceStars: string;
  priceApprox: string;
  credits: string;
  featured?: boolean;
  en: { name: string; tagline: string; cta: string; features: string[] };
  ru: { name: string; tagline: string; cta: string; features: string[] };
}

export const PRICING_TIERS: PricingTier[] = [
  {
    id: 'free',
    priceStars: '0 ⭐',
    priceApprox: '$0',
    credits: 'Unlimited browser',
    en: {
      name: 'Web Studio',
      tagline: 'Zero-upload browser tool & audit',
      cta: 'Open Studio',
      features: [
        'Unlimited Realism Audit (52-photo ruler)',
        'All 6 smartphone presets live in browser',
        'Before/after slider + instant PNG/JPEG download',
        '100% private — photos never leave your device',
      ],
    },
    ru: {
      name: 'Веб-студия',
      tagline: 'Без загрузки на сервер и без регистрации',
      cta: 'Открыть студию',
      features: [
        'Безлимитный аудит по линейке из 52 реальных фото',
        'Все 6 пресетов смартфона прямо в браузере',
        'Слайдер «до/после» + скачивание PNG/JPEG',
        '100% приватно — фото не уходят с устройства',
      ],
    },
  },
  {
    id: 'starter',
    priceStars: '150 ⭐',
    priceApprox: '~$3–$5',
    credits: '25 HD',
    en: {
      name: 'Starter Pack',
      tagline: 'Pay-as-you-go for creators',
      cta: 'Telegram Bot',
      features: [
        '25 clean HD photo exports (full Python ISP)',
        'Or up to 5 short videos (≤15s, 1080p, H.264)',
        'No subscription, credits never expire',
        'Free watermarked preview before paying',
      ],
    },
    ru: {
      name: 'Старт',
      tagline: 'Разовый пакет без подписки',
      cta: 'Запустить в TG',
      features: [
        '25 чистых HD-фото (полный Python ISP-пайплайн)',
        'Или до 5 коротких видео (≤15с, 1080p, H.264)',
        'Без автосписаний — кредиты не сгорают',
        'Бесплатное превью с водяным знаком до оплаты',
      ],
    },
  },
  {
    id: 'creator',
    priceStars: '490 ⭐',
    priceApprox: '~$12–$19',
    credits: '100 HD',
    featured: true,
    en: {
      name: 'Creator Pack',
      tagline: 'Best value for UGC & 3D artists',
      cta: 'Telegram Bot',
      features: [
        '100 HD exports or 20 short video clips',
        'Double H.264 messenger re-compression pass',
        'Priority processing & JSON audit reports',
        'Automatic credit refund on any failed job',
      ],
    },
    ru: {
      name: 'Креатор',
      tagline: 'Выгодный пакет для UGC и 3D-художников',
      cta: 'Запустить в TG',
      features: [
        '100 HD-фото или 20 коротких видеоклипов',
        'Двойное пережатие H.264 «под мессенджер»',
        'Приоритетная очередь + JSON-отчёт аудита',
        'Автоматический возврат кредитов при сбое',
      ],
    },
  },
  {
    id: 'studio',
    priceStars: '1290 ⭐',
    priceApprox: '~$32–$45',
    credits: '300 HD',
    en: {
      name: 'Studio / Agency',
      tagline: 'Batch volume & MIT CLI self-host option',
      cta: 'View Open-Source CLI',
      features: [
        '300 HD exports or 60 short video clips',
        'Exact Python CLI (`realphone`) included on GitHub',
        'EXR 16/32-bit Blender workflow compatibility',
        'Commercial SaaS-friendly MIT core engine',
      ],
    },
    ru: {
      name: 'Студия / Агентство',
      tagline: 'Большие объёмы + MIT CLI для своего сервера',
      cta: 'Открыть CLI на GitHub',
      features: [
        '300 HD-фото или 60 коротких видеоклипов',
        'Полный Python CLI (`realphone`) в открытом GitHub',
        'Совместимость с линейными EXR из Blender',
        'Ядро под MIT — можно разворачивать у себя',
      ],
    },
  },
];
