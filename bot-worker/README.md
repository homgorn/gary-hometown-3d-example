# RealPhone Lab Serverless Telegram Bot (`bot-worker/`)

100% serverless TypeScript bot running on **Cloudflare Workers Free (`$0/mo`)** with **grammY**, **Cloudflare D1**, **Telegram Stars (`XTR`)**, and **Telegram Mini App** integration (`https://realphone.r00m.ru/tma/`).

## Activate Live in 3 Commands (after creating bot in `@BotFather`)

```powershell
cd bot-worker
wrangler secret put BOT_TOKEN
wrangler secret put BOT_SECRET_TOKEN   # any random 32+ char string
```

Register webhook + Mini App menu button (replace `<TOKEN>`, `<SECRET>`):

```powershell
curl.exe -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" -H "Content-Type: application/json" -d "{\"url\":\"https://realphone-bot.r00m.ru/webhook\",\"secret_token\":\"<SECRET>\"}"
curl.exe -X POST "https://api.telegram.org/bot<TOKEN>/setChatMenuButton" -H "Content-Type: application/json" -d "{\"menu_button\":{\"type\":\"web_app\",\"text\":\"Studio\",\"web_app\":{\"url\":\"https://realphone.r00m.ru/tma/\"}}}"
```

## Optional Heavy Video Worker (Docker)

If you want server-side HD video (`≤15s`, `ffmpeg H.264`) and full Python self-guided NR, run the root `Dockerfile` on any VPS / Fly.io / Cloud Run / Cloudflare Containers:

```bash
docker compose up -d --build
wrangler secret put REALPHONE_API_URL
wrangler secret put REALPHONE_API_SECRET
```

## Local Checks

```bash
npm install
npm run typecheck
npm test
```
