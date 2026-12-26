# Deploying RealPhone Lab to Cloudflare (`realphone.r00m.ru`)

The `web/` Astro site uses **Cloudflare Workers with Static Assets** (`wrangler.jsonc`) — the 2026 Cloudflare standard for fast static sites + future API/D1/R2 bindings.

## One-Command Deploy

```bash
cd web
npm install
npm run check:all     # astro build + scripts/check-seo.mjs
npx wrangler login    # once
npx wrangler deploy   # publishes to https://realphone.r00m.ru
```

Override domain or Telegram bot link via env vars before building:

```bash
SITE_URL=https://realphone.r00m.ru PUBLIC_TG_BOT_URL=https://t.me/YOUR_BOT npm run build
```

## Post-Deploy SEO & GEO Checklist

1. **Google Search Console**: verify `realphone.r00m.ru`, submit `https://realphone.r00m.ru/sitemap-index.xml`.
2. **Yandex.Webmaster**: verify site, submit sitemap, enable **IndexNow** ping for `/ru/` updates.
3. **Verify AI crawler access**: confirm `curl https://realphone.r00m.ru/robots.txt`, `/llms.txt`, and `/llms-full.txt` return `HTTP 200` with `text/plain; charset=utf-8`.
4. **Cloudflare Dashboard**: enable **Web Analytics** (cookie-less, zero consent banner) and configure optional Turnstile when adding paid web API endpoints.
5. **Rich Results Test**: verify `FAQPage`, `WebApplication`, `Article`, and `BreadcrumbList` JSON-LD parse cleanly.
