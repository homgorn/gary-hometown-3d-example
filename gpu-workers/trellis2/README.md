# TRELLIS.2 RunPod Serverless Worker (Option Б)

Converts 1 product/object photo → PBR `.glb` using **Microsoft TRELLIS.2-4B (MIT)** on **RunPod Serverless** (A40 / L40S / A100 24GB+ VRAM) and uploads output to **Cloudflare R2**.

## Required Env Vars (RunPod Endpoint)
- `R2_ENDPOINT_URL=https://<ACCOUNT_ID>.r2.cloudflarestorage.com`
- `R2_ACCESS_KEY_ID=...`
- `R2_SECRET_ACCESS_KEY=...`
- `R2_BUCKET=realphone-3d-assets`
- `PUBLIC_R2_BASE_URL=https://assets.r00m.ru`

## Required Secrets (`bot-worker/`)
```powershell
wrangler secret put RUNPOD_API_KEY
wrangler secret put RUNPOD_TRELLIS_ENDPOINT_ID
wrangler secret put RUNPOD_WEBHOOK_SECRET
```
