# Feature Specification: Room Video → Walkable 3DGS Tour (`DA3/VGGT + gsplat + R2 + Spark Viewer`)

**Feature Branch**: `006-video-to-3dgs-tour`  
**Created**: 2026-12-27  
**Status**: In Implementation (control plane + shareable `/tour/` viewer + GPU worker live; awaiting user's `RUNPOD_API_KEY`, `R2` enable, and `BOT_TOKEN` for paid GPU execution)

---

## Goal & Monetization

Convert a **15–60s handheld room walkthrough video** into a **shareable, walkable 3D tour URL** (`https://realphone.r00m.ru/tour/?id=<slug>`) combining:
- **Visual Layer:** 3D Gaussian Splatting (`.ply` / `.spz`) generated via **ByteDance Depth Anything 3 (`DA3NESTED-GIANT-LARGE`, `infer_gs=True`)** with optional **`gsplat`** refinement (bypasses slow COLMAP!).
- **Collision Layer:** Companion `.glb` proxy geometry exported from the exact same forward pass (`export_format="npz-glb-gs_ply-gs_video"`).
- **Web Viewer:** Existing **Three.js + World Labs Spark 2.0** engine (`https://realphone.r00m.ru/tour/?id=<slug>`), reading scene metadata from `GET /api/assets/<slug>` on Cloudflare D1 + streaming `.spz`/`.ply`/`.glb` directly from **Cloudflare R2**!

- **Estimated GPU COGS:** `~$0.20–$1.50` per room tour on RunPod Serverless A100/L40S.
- **Pricing (Telegram Stars `XTR`):** **900 ⭐ / ~$19–$29** Starter Listing (real estate / rentals / interiors / showrooms), Agency bundles later.

## Architecture

1. **Shareable Tour Viewer (`web/src/pages/tour.astro`):**
   - Clean `noindex` shareable route (privacy for client properties!) reading `?id=<slug>` (or demo `?demo=cafe` loading built-in `blocks.py` café).
   - Fetches `GET https://realphone-bot.r00m.ru/api/assets/<slug>` → loads **SplatMesh** (`.spz`/`.ply`) + invisible/toggleable **GLB collision proxy** via `GLTFLoader` + `WASD` / mobile D-pad walkthrough + Copy Share Link button!
2. **Control Plane (`bot-worker/`):**
   - `POST /api/gen/video-to-tour` → verifies `initData`, validates SSRF-safe HTTPS video URL + duration cap (≤90s), charges credits atomically, creates `gen_jobs` row (`kind='vid2tour'`), dispatches to `RUNPOD_3DGS_ENDPOINT_ID` with webhook `/webhooks/runpod`.
   - `GET /api/assets/:slug` → returns published `.glb` / `.spz` / `.ply` URLs, license, dimensions, view count increment.
   - `GET /api/gen/status?jobId=<id>` → authenticated or job-token polling fallback.
3. **GPU Worker (`gpu-workers/video-3dgs/`):**
   - Dockerized RunPod Serverless worker using `DepthAnything3.from_pretrained("depth-anything/DA3NESTED-GIANT-LARGE")`.
   - Extracts keyframes via `ffmpeg`/`cv2` (target FPS capped by frame budget, default max 48 keyframes for fast VRAM-safe inference!).
   - Runs `model.inference(..., export_format="npz-glb-gs_ply-gs_video", infer_gs=True)`.
   - Optionally refines with `gsplat` (env flag `ENABLE_GSPLAT_REFINE=0/1`).
   - Uploads `scene.ply` (or `.spz`) + `proxy.glb` + `thumb.jpg` to **Cloudflare R2** via S3-compatible `boto3` client, returns asset URLs + frame count + timing.

## Functional Requirements & Security
- Strict SSRF protection on submitted video URLs.
- Atomic credit reservation + guaranteed refund on RunPod failure/timeout.
- Shareable tour pages set `noindex,nofollow` by default so private apartment scans don't leak to search engines unless owner opts in.
- CORS enabled on R2 bucket for `https://realphone.r00m.ru` (`GET`, `HEAD`, `Range`).
- Clear `503` setup status when `RUNPOD_API_KEY` or `R2` is not yet configured.

## Acceptance Criteria
- `https://realphone.r00m.ru/tour/?demo=cafe` renders cleanly and works with `WASD`/touch right now at `$0`.
- `bot-worker` endpoints (`/api/gen/photo-to-glb`, `/api/gen/video-to-tour`, `/api/gen/status`, `/webhooks/runpod`, `/api/assets/:slug`) typecheck, pass unit tests, and deploy live.
- `gpu-workers/video-3dgs/` passes Python compile + offline mocked handler tests.
- Bilingual SEO/GEO pages `/en/tools/video-to-3d-tour/` and `/ru/tools/video-v-3d-tur/` live on `realphone.r00m.ru`.
