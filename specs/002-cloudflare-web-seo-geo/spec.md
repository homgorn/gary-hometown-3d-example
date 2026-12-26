# Feature Specification: RealPhone Lab Cloudflare Web Service (EN + RU, Full SEO & GEO)

**Feature Branch**: `002-cloudflare-web-seo-geo`  
**Created**: 2026-12-27  
**Status**: Approved (user confirmed `*.r00m.ru` Cloudflare subdomain, `RealPhone Lab` brand, allow ALL crawlers for GEO)  
**Spec Pair**: Complements `specs/001-realphone-mvp/spec.md`

---

## Goals & Product Positioning

Launch **`RealPhone Lab`** at `https://realphone.r00m.ru` (configurable via single `SITE_URL` env var) on **Cloudflare Workers with Static Assets** (`output: 'static'` Astro build):

- **Zero-cost acquisition engine**: Unlimited free browser-side **Realism Audit** + **interactive before/after smartphone-look preview** (`\$0.00` compute cost — photos never leave the user's device!).
- **Bilingual SEO + GEO magnet**: Full English (`/en/`) and Russian (`/ru/`) content architecture with verified quantitative data from the 52-photo ruler (`review/photo_stats.csv`, attributed CC BY 4.0 to Gary 曹淦) so both search engines (Google, Yandex) and AI answer engines (ChatGPT Search, Perplexity, Claude, Google AI Overviews) cite RealPhone Lab verbatim.
- **Clear monetization funnel**: Free instant browser preview & audit → paid HD batch / 5–15s video / API / Telegram Bot (`Telegram Stars` + SaaS packs). Creative positioning only (3D renders, VFX, UGC ads, photography aesthetics — never fraud, KYC bypass, or deception).

## User Stories

### US1 — Instant Browser-Side Realism Audit & Smartphone Preview (P1 🎯)
Visitor drops any photo (JPG/PNG/WebP) directly on `/en/` or `/ru/` (or `/en/tools/...`) and gets in <0.5s with zero server upload:
- Objective metrics: `p5/p50/p95`, near-black % (`<40`), dead-white % (`>=250`), HSV saturation (`S50/S90`), Lab cast (`a*`, `b*`), Laplacian sharpness, flat %, edge density %, plus localized score (`0–100`) and top actionable issues.
- Interactive **draggable before/after comparison slider** across all 6 calibrated presets (`iPhone 14 Pro`, `Pixel 8`, `Night Corridor`, `Messenger 2×`, `Old Android`, `Subtle Raw`) rendered via Canvas 2D pixel pipeline with real optics/vignette/noise/tone-curve/sharpen math + 1-click download of processed PNG/JPEG!

### US2 — Real Python-Generated Preset Showcases (P1)
Every preset page (`/en/presets/<slug>/` & `/ru/presets/<slug>/`) displays **actual before/after images produced by our Python `realphone` engine** from CC BY 4.0 repo frames (`docs/images/v2s_side.jpg` 3D half, `docs/images/angles.jpg` tiles) — zero fake CSS-filter mockups!

### US3 — Full Technical SEO + GEO (EN + RU) (P1)
- Root `/` clean bilingual selector/landing with instant links to `/en/` and `/ru/` (canonical to `/en/`, `hreflang="x-default"`).
- `hreflang="en"`, `hreflang="ru"`, `hreflang="x-default"` on every page + canonical URLs + `trailingSlash: 'always'`.
- `sitemap-index.xml` (auto-generated via `@astrojs/sitemap` with i18n `xhtml:link` alternates).
- `robots.txt` explicitly **allowing ALL search & AI crawlers** (`*`, `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `PerplexityBot`, `ClaudeBot`, `Claude-Web`, `Google-Extended`, `Applebot-Extended`, `Googlebot`, `Yandex`) + sitemap reference.
- **`/llms.txt`** and **`/llms-full.txt`** with concise structured Markdown maps, exact preset specs, pricing, 52-photo benchmark tables, and FAQ (all `200 OK` links).
- **Schema.org JSON-LD** per page (`Organization`, `WebApplication`, `SoftwareApplication` with `Offer`, `FAQPage`, `HowTo`, `Article`, `BreadcrumbList`).
- **Pre-rendered OG images (`1200×630`)** for EN and RU (`og-en.jpg`, `og-ru.jpg`) + `favicon.svg` + `site.webmanifest`.
- **IndexNow** placeholder/key file + documented Google Search Console & Yandex.Вебмастер submission steps.
- `_headers` (security headers: `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, immutable caching for hashed assets) + `_redirects` + styled `404.html`.

### US4 — Editorial High-Trust Content & Monetization Pages (P2)
- Tool pages: `/tools/ai-photo-realism-audit/` & `/tools/iphone-look-filter/` (EN + RU equivalents).
- Use cases: `ugc-ads`, `blender-3d`, `ai-video` (EN + RU).
- Flagship E-E-A-T guide: **Real Photo Light Ruler** with real quantile tables computed from `review/photo_stats.csv` (EN + RU, full CC BY 4.0 attribution).
- Pricing (Starter / Creator / Agency + Telegram Stars equivalents), FAQ, Privacy (explicit client-side zero-upload promise + future API 10-min TTL), Credits/Licenses (MIT + CC BY 4.0).

## Non-Goals (Phase 1 Web)
- Server-side video transcoding directly inside Cloudflare Workers JS isolate (handled by Python `realphone` VPS / Telegram Bot / future Cloudflare Containers).
- User auth database / live Stripe charge webhooks (wait until first 50 bot/web waitlist users validate demand).
- Unnecessary client JS frameworks (zero React/Vue bloat — pure Astro + tiny vanilla TS island!).

## Success Criteria
- `npm run build` succeeds cleanly with zero warnings/errors and generates valid static HTML for every EN/RU route, `sitemap-index.xml`, `robots.txt`, `llms.txt`, `llms-full.txt`, and `404.html`.
- Real headless Chromium / Playwright verification passes: zero console/page errors, desktop + mobile layout intact, live slider/preset switching works on a real uploaded image, audit returns finite numbers.
- Lighthouse audit checks Performance, Accessibility, Best Practices, and SEO (`>= 95` target).
- Ready to deploy to `realphone.r00m.ru` in one command (`npm run deploy` via `wrangler.jsonc` Cloudflare Workers Static Assets).
