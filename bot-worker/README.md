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

## Activate Generative 3D Workers (Options Б & В — RunPod + R2)

1. Enable **R2 Object Storage** in Cloudflare Dashboard → create bucket `realphone-3d-assets` → attach custom domain (e.g., `assets.r00m.ru`) or public `r2.dev` URL with CORS allowing `GET, HEAD` from `https://realphone.r00m.ru`.
2. Build and deploy two RunPod Serverless GPU endpoints from:
   - `gpu-workers/trellis2/Dockerfile` (A40 / L40S / A100 ≥24 GB VRAM — Microsoft TRELLIS.2 MIT)
   - `gpu-workers/video-3dgs/Dockerfile` (A40 / L40S / A100 — ByteDance Depth Anything 3 `infer_gs=True`)
3. Set R2 env vars (`R2_ENDPOINT_URL`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`, `PUBLIC_R2_BASE_URL`) on both RunPod endpoints, then configure the Cloudflare Worker secrets:

```powershell
cd bot-worker
wrangler secret put RUNPOD_API_KEY
wrangler secret put RUNPOD_TRELLIS_ENDPOINT_ID
wrangler secret put RUNPOD_3DGS_ENDPOINT_ID
wrangler secret put RUNPOD_WEBHOOK_SECRET
wrangler secret put PUBLIC_R2_BASE_URL
```

Until those secrets are set, `POST /api/gen/photo-to-glb` and `POST /api/gen/video-to-tour` safely return HTTP `503` (`gpu_backend_not_configured`), while `/tour/?demo=cafe` and `/api/assets/cafe-demo` work immediately at `$0/mo`.

## Local Checks

```bash
npm install
npm run typecheck
npm test
```
