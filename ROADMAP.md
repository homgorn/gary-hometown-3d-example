# Roadmap — RealPhone Lab & Walkable 3D Studio

**Updated:** 2026-12-27 | **Live Site:** https://realphone.r00m.ru | **Bot Worker:** https://realphone-bot.r00m.ru

## ✅ Completed (Phase 0–1 + Option A)

- [x] **Upstream Audit & Windows Fixes** (`CODE_REVIEW.md`, `bl.py`, `v2s.py`, `review/tools/` Windows path fixes, `match_camera.py` argparse/Unicode/labels, `post/README.md` link fix)
- [x] **RealPhone Core Library (`realphone/`)** — CPU-only SDR photo, 52-photo Realism Audit, streaming `ffmpeg` video, 6 calibrated presets, lazy `OpenEXR`, 28/28 `pytest` passed
- [x] **Cloudflare Web Service (`web/`)** — Astro 5 Workers Static Assets, 39 static HTML pages (EN + RU), full SEO & GEO (`llms.txt`, `llms-full.txt`, JSON-LD, `hreflang`, all AI crawlers allowed), Lighthouse **100/100/100/100** (Accessibility, Best Practices, SEO, Agentic Browsing)
- [x] **Serverless Telegram Bot Core (`bot-worker/`)** — `grammY` + Cloudflare D1 (`realphone-bot-db`, `EEUR`) + Telegram Stars (`XTR`) + Web Crypto `initData` HMAC-SHA256 + Mini App `/tma/` + Dockerized FastAPI `api/server.py`
- [x] **Option A — Walkable 3D & 3DGS Browser Viewer** — `Three.js` + `@sparkjsdev/spark` (World Labs Spark), built-in walkable Café room from `video-to-scene/scene/cafe/blocks.py` (`WASD` + mouse look + day/late-night toggle + wall collision), local drag-and-drop for `.glb`/`.gltf`/`.ply`/`.splat`/`.spz`/`.ksplat`/`.sog` + `lights.json`

## 🔜 Next Up (Deferred by User Priority: Site First, Bot Later)

### Phase 2 — Activate Monetization & Indexing (Option Г)
- [ ] Create `@BotFather` bot, configure `BOT_TOKEN` & `BOT_SECRET_TOKEN` via `wrangler secret put`, register webhook & Mini App menu button
- [ ] Set `PUBLIC_TG_BOT_URL=https://t.me/<username>` on `web/` and redeploy
- [ ] Verify `realphone.r00m.ru` in Google Search Console & Yandex.Webmaster; enable IndexNow + Cloudflare Web Analytics
- [ ] Optionally deploy `Dockerfile` (`api/server.py`) to VPS (\$3–\$5/mo) or Cloudflare Containers for paid HD video (`≤15s`)

### Phase 3 — Photo → 3D Object MVP (Option Б) — *In Progress (Control Plane Shipped)*
- [x] Spec Kit SDD (`specs/005-photo-to-glb-trellis/spec.md`) + D1 migration `0003_gen3d_jobs.sql` (`gen_jobs`, `published_assets`)
- [x] Worker endpoints (`POST /api/gen/photo-to-glb`, `GET /api/gen/status`, `POST /webhooks/runpod` constant-time auth + auto-refund, `GET /api/assets/:slug`) & Stars pack `img2glb_1` (25 cr / 75 ⭐)
- [x] RunPod Serverless worker Dockerfile (`gpu-workers/trellis2/`, Microsoft TRELLIS.2-4B MIT) + offline pytest
- [x] Bilingual pages (`/en/tools/photo-to-3d/`, `/ru/tools/foto-v-3d/`) + TMA pack buttons
- [ ] Enable Cloudflare R2 (`realphone-3d-assets`) + deploy RunPod endpoint + set `RUNPOD_*` secrets for live GPU billing

### Phase 4 — Video → Walkable 3DGS Room Tour (Option В) — *In Progress (Control Plane & Viewer Shipped)*
- [x] Spec Kit SDD (`specs/006-video-to-3dgs-tour/spec.md`) + shareable `/tour/?id=<slug>` & `/tour/?demo=cafe` viewer (Three.js + Spark 2.0 + Copy Link)
- [x] Worker endpoint (`POST /api/gen/video-to-tour`) & Stars pack `vid2tour_1` (300 cr / 900 ⭐)
- [x] RunPod Serverless worker Dockerfile (`gpu-workers/video-3dgs/`, ByteDance Depth Anything 3 `infer_gs=True`) + offline pytest
- [x] Bilingual pages (`/en/tools/video-to-3d-tour/`, `/ru/tools/video-v-3d-tur/`)
- [ ] Enable Cloudflare R2 + deploy RunPod DA3 endpoint + set `RUNPOD_*` secrets; add collision proxy auto-extraction + `gsplat` refinement pass

### Phase 5 — Ecosystem & Growth
- [ ] Single-file HTML Point-Picker for `video-to-scene/tools/match_camera.py`
- [ ] Optional **Cloudflare R2** hosted compressed `cafe.glb` (Draco/Meshopt/WebP <15 MB) so 1-click button loads full textured café remotely without exceeding 25 MiB Static Assets cap
- [ ] Smartphone mic spatial/AGC audio filter extracted from `audio/`
- [ ] Upgrade local Blender `5.2 → 5.3` for native `.ply`/`.spz` Gaussian Splatting editing
- [ ] Global `.com`/`.app` domain alias alongside `realphone.r00m.ru`
- [ ] Address transitive `npm audit` dev-dependency advisories in `web/`
