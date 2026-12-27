# RealPhone Lab & Old Home in Jiangnan (English Guide)

[Hub](README.md) · [Русский](README.ru.md) · [中文原版](README.zh.md) · [Code Review](CODE_REVIEW.md)

This fork extends [garycaogan/gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d) with:
1. **`realphone/`** — A standalone, CPU-first, MIT-licensed Python package turning upstream `post/phone.py` and `review/tools/stats.py` into an SDR photo (`.jpg/.png/.webp`), short video (`.mp4/.mov/.webm`), `.exr`, and quantitative **Realism Audit** engine with **6 calibrated presets**.
2. **`web/`** — An Astro 5 static service site built for **Cloudflare Workers with Static Assets** (`realphone.r00m.ru`) featuring a **zero-upload browser studio**, real Python-generated before/after sliders, bilingual `/en/` + `/ru/` pages, and full SEO + **GEO** optimization (`llms.txt`, `llms-full.txt`, JSON-LD, `hreflang`, `robots.txt` allowing all AI search/retrieval crawlers).
3. **`bot/`** — A decoupled **Telegram Bot** backend with SQLite ledger, idempotent **Telegram Stars (`XTR`)** billing, automatic credit refunds on failures, and 10-minute temp cleanup.
4. **Windows & Cross-Platform Fixes** — [`bl.py`](bl.py) and [`v2s.py`](v2s.py) Python launchers, Unicode-safe image I/O, fixed `.rsplit('/review/')` Windows path bugs in `review/tools/`, fixed `post/README.md` broken link, and hardened `video-to-scene/tools/match_camera.py` (`argparse`, missing-file error, labeled `--draw`).

## Local Setup & CLI

```bash
pip install -r requirements-realphone.txt pytest
python -m realphone presets --lang en
python -m realphone photo input.jpg out.jpg --preset iphone14_day --strength 0.85 --compare cmp.jpg
python -m realphone audit input.jpg --lang en --json
python -m realphone video clip.mp4 out.mp4 --preset pixel8_walk --max-sec 15
```

For linear `.exr` frames (Blender Cycles), install `OpenEXR>=3.3` and run `python -m realphone exr frame.exr out.jpg` or use upstream `post/phone.py`.

## Six Calibrated Presets

- `iphone14_day` — Flagship daylight, subtle distortion, ~1.3px edge transition, gentle bloom.
- `pixel8_walk` — Natural handheld 1080p look, cooler shadows, restrained saturation.
- `night_corridor` — Dim indoor ISO 1600, matte lifted black floor (~10/255), chroma NR smear.
- `messenger_2x` — Shared Telegram/WhatsApp triple-pass lossy JPEG 4:2:0 softness.
- `old_android` — Stronger CA/vignette, crunchy halos, compressed 2010s dynamic range.
- `subtle_raw` — Light optical finish preserving crisp resolution for Blender/Unreal portfolios.

## Upstream Blender 5.2 Workflows (Windows-Ready)

Download heavy scene files (`laojia.blend`, `scene-tex.zip`, `cafe.blend`, `cafe.glb`, `cafe-tex.zip`) from [upstream Releases](https://github.com/garycaogan/gary-hometown-3d/releases), then run:

```bash
python bl.py which
python bl.py preview --mods house_in,hall --cam 0,4.52,1.22 --look -0.03,3.65,0.98 --res 480x270 --spp 16 --out out/table.jpg
python v2s.py match examples/cafe_match.json --draw out/match.jpg
```

Note: Building and rendering full 1080p Cycles animations (1,380 frames) needs ~10 GB VRAM (cloud T4s cost Gary ~$11 final / ~$34 with tests). See [docs/en/adjustments-and-ruler.md](docs/en/adjustments-and-ruler.md) and [docs/云渲染.md](docs/云渲染.md).

## Links & Roadmap

- Live Site & Browser Studio: `https://realphone.r00m.ru/en/`
- Walkable 3D & 3DGS Viewer (`WASD`, `.GLB`/`.SPZ`/`.PLY`): `https://realphone.r00m.ru/en/showcase/3d-viewer/`
- Photo → 3D `.GLB` (Option Б, TRELLIS.2 MIT): `https://realphone.r00m.ru/en/tools/photo-to-3d/`
- Video → 3DGS Room Tour (Option В, DA3 + Spark): `https://realphone.r00m.ru/en/tools/video-to-3d-tour/` · Demo: `https://realphone.r00m.ru/tour/?demo=cafe`
- Telegram Mini App: `https://realphone.r00m.ru/tma/`
- Serverless Bot API (`grammY` + D1 `realphone-bot-db`): `https://realphone-bot.r00m.ru/api/health` · `/api/roadmap`
- Deep Research (Dec 2026 Walkable 3D & 3DGS): [docs/research/2026-12-walkable-3d-and-3dgs.md](docs/research/2026-12-walkable-3d-and-3dgs.md)
- Roadmap (Options А / Б / В / Г): [ROADMAP.md](ROADMAP.md) · Wiki: [docs/wiki/Home.md](docs/wiki/Home.md)

## Cloudflare Deployment & Telegram Bot

- Web deploy guide: [docs/en/cloudflare-deploy.md](docs/en/cloudflare-deploy.md)
- Telegram bot guide: [bot/README.md](bot/README.md)
- SDD / Spec Kit docs: [`.specify/memory/constitution.md`](.specify/memory/constitution.md), [`specs/001-realphone-mvp/`](specs/001-realphone-mvp/spec.md), [`specs/002-cloudflare-web-seo-geo/`](specs/002-cloudflare-web-seo-geo/spec.md)

## Credits & License

Code is **MIT** ([LICENSE](LICENSE), `Copyright (c) 2026 Gary (曹淦)`). Scenes, textures, docs, `review/photo_stats.csv`, and demo frames are **CC BY 4.0** ([LICENSE-场景和文档.md](LICENSE-场景和文档.md)) — attribution: *«江南老家，Gary 曹淦» / «照着 AI 视频建三维，Gary 曹淦»*, https://github.com/garycaogan/gary-hometown-3d.
