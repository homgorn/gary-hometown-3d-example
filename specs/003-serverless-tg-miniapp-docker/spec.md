# Feature Specification: Serverless Telegram Bot + Mini App + Docker Worker (`003`)

**Feature Branch**: `003-serverless-tg-miniapp-docker`  
**Created**: 2026-12-27  
**Status**: Approved by user (Cloudflare Free plan, JS/TS serverless Telegram bot, Mini App, Docker Python engine)

## Architecture Decision

1. **Telegram Bot + Mini App API (`bot-worker/`) — Cloudflare Workers Free (`\$0/mo`)**
   - Framework: `grammY` (`webhookCallback(bot, "cloudflare-mod", { secretToken })`).
   - Database: **Cloudflare D1** (`realphone-bot-db`, SQLite at edge — free tier: 10 DBs, 500 MB/DB, 5M reads/day, 100k writes/day).
   - Payments: **Telegram Stars (`XTR`)** with `provider_token: ""`, `pre_checkout_query` answered within <1s (limit 10s), and idempotent `successful_payment` deduplication via `UNIQUE(external_charge_id)` in D1.
   - Mini App Auth: Web Crypto HMAC-SHA256 validation (`secret_key = HMAC_SHA256(key="WebAppData", data=BOT_TOKEN)`), constant-time hex compare, and `auth_date` expiry check (≤24h).
   - Security: Strict CORS allowlist (`https://realphone.r00m.ru`), `X-Telegram-Bot-Api-Secret-Token` validation, no hardcoded tokens, zero raw user media stored in D1.
2. **Telegram Mini App (`web/src/pages/tma.astro`)**
   - Dedicated `noindex` fast entry route loading `https://telegram.org/js/telegram-web-app.js` **without affecting the 38 SEO/GEO pages**.
   - Auto-detects Telegram user language (`ru`/`en`), expands full height (`WebApp.expand()`), runs zero-upload Canvas Realism Audit + 6 live smartphone presets right inside Telegram WebView (bypassing Worker memory limits entirely at `\$0` compute!), and triggers native `WebApp.openInvoice()` via `bot-worker` `/api/create-invoice`!
3. **Optional Heavy Python Worker (`api/` + `Dockerfile`)**
   - FastAPI HTTP service wrapping `realphone/` (full self-guided NR, linear EXR, streaming `ffmpeg` video ≤15s) behind `Authorization: Bearer <API_SECRET>` and 10-minute ephemeral temp cleanup.
   - Runs unchanged on any \$3–\$5/mo VPS, Fly.io, Cloud Run, Railway, or **Cloudflare Containers** when scaling beyond Free plan.

## Acceptance Criteria
- `bot-worker/` type-checks (`tsc --noEmit`), passes unit tests (`node --test` / `vitest`) verifying HMAC validation (valid, tampered, expired, wrong key), Stars pack lookup, and idempotent credit ledger logic, and deploys live with D1 schema migrated remotely.
- `web/` builds cleanly with `/tma/` + updated `check-seo.mjs` (exempting `/tma/` `noindex` intentionally while still verifying all 38 public SEO pages).
- `api/` + `Dockerfile` + `docker-compose.yml` pass Python compile checks & offline FastAPI/handler unit tests.
- All changes pushed cleanly to `origin` (`homgorn/gary-hometown-3d-example`).
