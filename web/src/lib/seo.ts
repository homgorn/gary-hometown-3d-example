import { BRAND, GITHUB_FORK_URL, SITE_URL, TG_BOT_URL, UPSTREAM_URL, type Lang } from '../data/site';

export interface SeoProps {
  title: string;
  description: string;
  lang: Lang;
  pathEn: string;
  pathRu: string;
  ogImage?: string;
  type?: 'website' | 'article';
  noindex?: boolean;
  schemas?: Record<string, unknown>[];
}

export function absUrl(path: string): string {
  const normalized = path.startsWith('/') ? path : `/${path}`;
  return `${SITE_URL}${normalized}`;
}

export function orgSchema() {
  return {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: BRAND,
    url: SITE_URL,
    logo: absUrl('/favicon.svg'),
    sameAs: [GITHUB_FORK_URL, UPSTREAM_URL, TG_BOT_URL],
  };
}

export function webAppSchema(lang: Lang, url: string) {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebApplication',
    name: BRAND,
    url,
    applicationCategory: 'MultimediaApplication',
    operatingSystem: 'Any (Web Browser, Windows, macOS, Linux)',
    inLanguage: lang,
    isAccessibleForFree: true,
    offers: {
      '@type': 'Offer',
      price: '0',
      priceCurrency: 'USD',
    },
    description:
      lang === 'ru'
        ? 'Бесплатный браузерный аудит реализма фото по 52 эталонным снимкам и 6 калиброванных пресетов камеры смартфона без загрузки на сервер.'
        : 'Free zero-upload browser realism audit benchmarked against 52 real smartphone photos and 6 calibrated phone camera ISP presets.',
  };
}

export function faqSchema(items: { q: string; a: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: items.map((it) => ({
      '@type': 'Question',
      name: it.q,
      acceptedAnswer: {
        '@type': 'Answer',
        text: it.a,
      },
    })),
  };
}

export function breadcrumbSchema(items: { name: string; url: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, idx) => ({
      '@type': 'ListItem',
      position: idx + 1,
      name: it.name,
      item: absUrl(it.url),
    })),
  };
}
