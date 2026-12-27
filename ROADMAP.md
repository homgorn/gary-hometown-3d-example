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

### Phase 3 — Photo → 3D Object MVP (Option Б)
- [ ] Wrap **Microsoft TRELLIS / TRELLIS.2** (MIT License) on RunPod / Modal serverless GPU (`~$0.05–$0.20/asset`)
- [ ] Expose `/v1/img2glb` → store `.glb` in **Cloudflare R2** (bypasses 25 MiB Static Assets cap)
- [ ] Open generated `.glb` directly inside `realphone.r00m.ru` Walkable 3D Viewer & charge **$1–$5/SKU** (Telegram Stars / Stripe)

### Phase 4 — Video → Walkable 3DGS Room Tour (Option В)
- [ ] Cloud GPU pipeline: **VGGT / Depth Anything 3** (pose + depth) → **`gsplat`** (3DGS) → auto-simplified collision proxy mesh → `.spz`/`.sog`
- [ ] Hosted shareable tour URLs (`*.r00m.ru/tour/<id>/`) backed by R2 + **Three.js + Spark 2.0** or **PlayCanvas**
- [ ] Target vertical: real estate / rentals / interiors (**$19–$79 per listing**)

### Phase 5 — Ecosystem & Growth
- [ ] Single-file HTML Point-Picker for `video-to-scene/tools/match_camera.py`
- [ ] Optional **Cloudflare R2** hosted compressed `cafe.glb` (Draco/Meshopt/WebP <15 MB) so 1-click button loads full textured café remotely without exceeding 25 MiB Static Assets cap
- [ ] Smartphone mic spatial/AGC audio filter extracted from `audio/`
- [ ] Upgrade local Blender `5.2 → 5.3` for native `.ply`/`.spz` Gaussian Splatting editing
- [ ] Global `.com`/`.app` domain alias alongside `realphone.r00m.ru`
- [ ] Address transitive `npm audit` dev-dependency advisories in `web/`
