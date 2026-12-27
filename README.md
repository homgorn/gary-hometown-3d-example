# RealPhone Lab & Old Home in Jiangnan (Bilingual EN / RU Fork)

**English** · [Русский](README.ru.md) · [中文原版 (Upstream README)](README.zh.md) · [Code Review](CODE_REVIEW.md)

A Windows-ready, bilingual (**EN + RU**) fork of [garycaogan/gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d) that turns its MIT-licensed smartphone camera ISP (`post/phone.py`) and 52-photo quantitative realism ruler (`review/photo_stats.csv`) into a commercial-ready, CPU-first toolkit:

| Module | What it gives you | Stack |
| --- | --- | --- |
| **[`realphone/`](realphone/)** | Standalone SDR photo (`.jpg/.png/.webp`), short video (`.mp4/.mov`), `.exr`, and 52-photo **Realism Audit** engine + 6 calibrated presets | Pure Python, NumPy, OpenCV, Pillow, optional `ffmpeg` / `OpenEXR` |
| **[`web/`](web/)** | Bilingual **EN + RU** service site for **Cloudflare Workers Static Assets** (`realphone.r00m.ru`) with zero-upload browser studio, full SEO + **GEO** (`llms.txt`, JSON-LD, `hreflang`, all AI crawlers allowed) | Astro 5, TypeScript, Canvas 2D |
| **[`bot-worker/`](bot-worker/)** | Serverless **Telegram Bot** + Mini App API (`grammY` + **Cloudflare D1** `realphone-bot-db` + **Stars `XTR`** + HMAC `initData` auth) — live at `realphone-bot.r00m.ru` | TypeScript, Cloudflare Workers Free |
| **[`api/`](api/) & [`Dockerfile`](Dockerfile)** | Optional heavy Python HD/video HTTP backend (`ffmpeg` + bearer auth + TTL cleanup) for VPS or Cloudflare Containers | FastAPI, Docker |
| **[`gpu-workers/`](gpu-workers/)** | RunPod Serverless GPU Dockerfiles: **TRELLIS.2-4B (`MIT`)** photo → `.glb` (Option Б) and **Depth Anything 3 (`infer_gs=True`)** video → 3DGS room tour (Option В) | CUDA, PyTorch, RunPod, R2 |
| **[`docs/wiki/`](docs/wiki/) & [`ROADMAP.md`](ROADMAP.md)** | Versioned Wiki, Dec 2026 [Walkable 3D & 3DGS research](docs/research/2026-12-walkable-3d-and-3dgs.md), and Options А / Б / В / Г roadmap | Markdown + D1 DB |
| **[`bl.py`](bl.py) / [`v2s.py`](v2s.py)** | Cross-platform Windows / macOS / Linux Python launchers replacing upstream Bash-only `./bl` and `video-to-scene/v2s` | Python stdlib + Blender 5.2 LTS |
| **[`.specify/`](.specify/) & [`specs/`](specs/)** | Spec-Driven Development (**GitHub Spec Kit**) constitution, monetization specs, plans, and TDD tasks | Spec Kit |

![Upstream side-by-side 3D scene](docs/images/v2s_side.jpg)

## Quick Links

- **English Guide:** [README.en.md](README.en.md) · [Adjustments & 52-Photo Ruler](docs/en/adjustments-and-ruler.md) · [Cloudflare Deploy & SEO/GEO](docs/en/cloudflare-deploy.md)
- **Русская документация:** [README.ru.md](README.ru.md) · [Разбор и линейка из 52 фото](docs/ru/adjustments-and-ruler.md) · [Деплой на Cloudflare и SEO/GEO](docs/ru/cloudflare-deploy.md)
- **Upstream Original (Chinese):** [README.zh.md](README.zh.md) · [video-to-scene/](video-to-scene/README.md) · [docs/我们做的调整.md](docs/我们做的调整.md)

## Quick Start (Windows / macOS / Linux)

```bash
# 1. Core CPU engine (no Blender, GPU, or OpenEXR required)
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements-realphone.txt pytest

python -m realphone presets --lang en
python -m realphone audit docs/images/v2s_side.jpg --lang ru
python -m realphone photo docs/images/v2s_side.jpg out_iphone.jpg --preset iphone14_day --compare out_cmp.jpg

# 2. Cross-platform Blender 5.2 launchers (fixes Bash-only upstream scripts on Windows)
python bl.py which
python bl.py --help
python v2s.py --help

# 3. Offline tests
pytest -v

# 4. Cloudflare Web Service (EN + RU, full SEO/GEO)
cd web && npm install && npm run check:all
```

## License & Attribution

- **Code** (`.py`, `.sh`, `.c`, `bl`, `v2s`, `realphone/`, `bot/`, `web/`): **MIT License** ([LICENSE](LICENSE), preserving `Copyright (c) 2026 Gary (曹淦)`).
- **Scenes, Textures, Docs, Reference Data & Images**: **CC BY 4.0** ([LICENSE-场景和文档.md](LICENSE-场景和文档.md)) — attributed to **«江南老家，Gary 曹淦» / «照着 AI 视频建三维，Gary 曹淦»** ([garycaogan/gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d)).
- Large `.blend`, `.glb`, and texture archives are NOT stored in git; download them from the [upstream Releases](https://github.com/garycaogan/gary-hometown-3d/releases).
