# Деплой RealPhone Lab на Cloudflare (`realphone.r00m.ru`)

Сайт в `web/` собран на **Astro 5** и настроен под **Cloudflare Workers with Static Assets** (`wrangler.jsonc`) — актуальный стандарт Cloudflare (2026) для мгновенной статики и последующего подключения API/D1/R2/Turnstile.

## Деплой одной командой

```bash
cd web
npm install
npm run check:all     # сборка Astro + проверка SEO/GEO/hreflang/JSON-LD/ссылок
npx wrangler login    # один раз
npx wrangler deploy   # выкат на https://realphone.r00m.ru
```

При необходимости переопределите домен и ссылку на Telegram-бота перед сборкой:

```powershell
$env:SITE_URL="https://realphone.r00m.ru"; $env:PUBLIC_TG_BOT_URL="https://t.me/YOUR_BOT"; npm run build
```

## Чеклист после деплоя (SEO + GEO)

1. **Яндекс.Вебмастер**: подтвердите `realphone.r00m.ru`, добавьте `https://realphone.r00m.ru/sitemap-index.xml` и включите **IndexNow**.
2. **Google Search Console**: подтвердите домен и отправьте `sitemap-index.xml`.
3. **Проверка AI-доступа (GEO)**: убедитесь, что `/robots.txt`, `/llms.txt` и `/llms-full.txt` отдают `200 OK` с `text/plain; charset=utf-8`.
4. **Cloudflare Web Analytics**: включите в панели (без cookies и баннеров согласия — не портит Core Web Vitals).
5. **Проверка микроразметки**: прогоните главную и гайд `/ru/guides/linejka-realnyh-foto/` в проверке расширенных результатов (`FAQPage`, `WebApplication`, `Article`, `BreadcrumbList`).
