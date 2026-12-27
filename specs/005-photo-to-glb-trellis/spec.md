# Feature Specification: Photo → 3D `.glb` (`microsoft/TRELLIS.2` via RunPod + Telegram Stars)

**Feature Branch**: `005-photo-to-glb-trellis`  
**Created**: 2026-12-27  
**Status**: In Implementation (control plane + GPU worker + UI live; awaiting user's `RUNPOD_API_KEY`, `R2` enable, and `BOT_TOKEN` for paid GPU execution)

---

## Goal & Monetization

Convert **1 product/prop photo** into a **PBR-textured `.glb` 3D mesh** (metallic, roughness, base color, normal/alpha) using **Microsoft TRELLIS.2-4B** (`MIT License`) on **RunPod Serverless** (A100/L40S/A40 24GB+ VRAM, scale-to-zero `$0` idle):

- **Estimated GPU COGS:** `~$0.05–$0.20` per `.glb` (20–60s active GPU time).
- **Pricing (Telegram Stars `XTR`):** **25 credits / asset** (`img2glb_1` = **75 ⭐** ~$1.50–$2.50 single, or included in credit packs).
- **Gross margin:** ~85–92% (zero idle GPU burn thanks to RunPod Serverless scale-to-zero).

## Architecture

1. **Client (Web `/en/tools/photo-to-3d/`, `/ru/tools/foto-v-3d/` & Mini App `/tma/`):**
   - Authenticated via Telegram `initData` HMAC-SHA256.
   - Uploads/passes input photo URL or presigned S3/R2 upload key to `bot-worker`.
2. **Control Plane (`bot-worker/` on Cloudflare Workers Free + D1 `realphone-bot-db`):**
   - `POST /api/gen/photo-to-glb` → verifies `initData`, atomically reserves credits in D1 (`chargeForJob`), creates `gen_jobs` row (`kind='img2glb'`, `status='queued'`), submits async `POST https://api.runpod.ai/v2/{RUNPOD_TRELLIS_ENDPOINT_ID}/run` with `webhook` pointing to `/webhooks/runpod?secret=<RUNPOD_WEBHOOK_SECRET>&jobId=<id>`.
   - `POST /webhooks/runpod` → verifies constant-time webhook secret, updates `gen_jobs` (`completed` / `failed`), records `published_assets` row (`glb_url`, `preview_url`, `size_bytes`, `expires_at`), or **atomically refunds credits** on failure.
   - `GET /api/gen/status?jobId=<id>` & `GET /api/assets/<slug>` → returns status & public asset metadata for `/tour/` & `/en/showcase/3d-viewer/`.
3. **GPU Worker (`gpu-workers/trellis2/`):**
   - Dockerized RunPod Serverless worker (`runpod.serverless.start({"handler": handler})`).
   - Loads `microsoft/TRELLIS.2-4B` once per cold start (`Trellis2ImageTo3DPipeline.from_pretrained`), runs inference (`seed`, `decimation_target`, `texture_size`), calls `o_voxel.postprocess.to_glb(...)`, uploads `.glb` via S3/R2 presigned PUT (or `boto3` S3 endpoint to Cloudflare R2), returns `{ "asset_url", "bytes", "triangles", "elapsed_sec" }`.

## Functional Requirements & Security
- Strict credit reservation **before** calling RunPod; automatic idempotent refund if RunPod submit fails or webhook reports `FAILED`/`CANCELLED`/`TIMED_OUT`.
- Webhook authentication via constant-time compare on `RUNPOD_WEBHOOK_SECRET`.
- Input URL allowlist / HTTPS-only SSRF protection (rejects `localhost`, private IPv4/IPv6 ranges, non-HTTP(S) schemes!).
- Transparent `503 backend_not_configured` response until `RUNPOD_API_KEY` and `RUNPOD_TRELLIS_ENDPOINT_ID` are set.
- Output `.glb` never stored in D1 (only metadata + object storage URL in R2).
- Attribution & license: `microsoft/TRELLIS.2` is **MIT** — commercial SaaS allowed.

## Acceptance Criteria
- `bot-worker` compiles & passes unit tests covering SSRF URL checks, webhook secret verification, credit refund paths, and RunPod payload builders.
- `gpu-workers/trellis2/` passes Python syntax compile & offline handler validation tests (mocked pipeline + S3 upload).
- Bilingual SEO/GEO pages `/en/tools/photo-to-3d/` and `/ru/tools/foto-v-3d/` live on `realphone.r00m.ru` with `check-seo.mjs` passing.
