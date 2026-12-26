# Research Notes: `gary-hometown-3d` Productization & Ecosystem (2026-12)

## 1. Upstream Repository Audit (`garycaogan/gary-hometown-3d` @ `e1b3d5e`)

- **Size & Structure**: ~10.9 MB git repo, 280 files checked out (316 tree objects). Releases host heavy assets separately:
  - `v1.0` (2026-12-24): `laojia.blend` (916 MB), `scene-tex.zip` (457 MB)
  - `v1.1` (2026-12-25): `cafe.blend` (62.9 MB), `cafe.glb` (60.3 MB), `cafe.lights.json` (14 KB), `cafe-tex.zip` (54.3 MB)
- **License Split (Verified from `LICENSE` and `LICENSE-场景和文档.md`)**:
  - Code (`.py`, `.sh`, `.c`, `bl`, `v2s`, `Dockerfile`): **MIT** — commercial SaaS/bot allowed with copyright notice.
  - Scenes, textures, docs, images, coordinate tables: **CC BY 4.0** — derivatives allowed commercially with attribution (`«江南老家，Gary 曹淦»` / `«照着 AI 视频建三维，Gary 曹淦»` + link to upstream repo).
  - External references: Poly Haven CC0, Cleveland Museum of Art CC0, audio links only (no audio committed).
- **Verified Upstream Bugs & Gaps**:
  1. `bl` and `video-to-scene/v2s` are Bash-only (macOS/Linux; Windows untested; `/tmp`, `nice -n 5`, `grep`, `mktemp`, macOS Blender paths).
  2. `review/tools/stats.py:6` and `review/tools/summary.py:3` use `.rsplit('/review/', 1)[0]`, which fails on Windows backslash paths.
  3. `post/README.md:101` references `review/NOTES.md`, which does not exist (renamed to `review/真照片尺子.md`).
  4. `video-to-scene/tools/match_camera.py`: uses raw `sys.argv` instead of `argparse`, crashes with `AttributeError` if `cv2.imread` returns `None`, and `--draw` omits point name labels.
  5. `post/phone.py` line 15 unconditionally runs `import OpenEXR` and expects linear HDR `.exr` only (blocking easy SDR `.jpg`/`.png`/`.mp4` usage).
  6. `video-to-scene/tools/export.py` exports `cafe.glb` without Draco/Meshopt/KTX2 compression (~60 MB file, ~540 MB VRAM estimate); upstream has never tested it in a web/game engine.
  7. 90% of engineering docs are Chinese-only; zero Russian docs.

## 2. Local Environment Baseline

- **OS**: Windows 11, PowerShell 5.1
- **Blender**: `5.2` installed at `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`
- **GPU**: `NVIDIA GeForce GTX 850M` (4096 MiB VRAM) — fine for CPU imaging, previews, Eevee; **insufficient** for 1080p Cycles full-scene (~10 GB VRAM) or 15 cm Warp smoke simulation.
- **Python**: `3.12` (`numpy`, `scipy`, `cv2`, `PIL` installed; `OpenEXR`, `soundfile`, `pyloudnorm` absent).
- **Other CLIs**: `node`, `ffmpeg`, `git`, `gh`, `uv`, `specify` (GitHub Spec Kit CLI).

## 3. External Ecosystem & Monetization Benchmarks (Dec 2026)

- **AI 3D / Video-to-3D SaaS Pricing**:
  - Asset/scene tools (Meshy, Tripo, 3D AI Studio) use tiered credit subscriptions (\$15–\$150/mo) + top-ups (\$0.10–\$1.00/asset).
  - Real estate / interior SaaS charges per listing (\$29–\$99) or agency seats (\$99–\$299+/mo).
  - Biggest churn driver in 3D/video AI SaaS: **"hallucination tax"** (burning paid credits on broken retries). Fix: **free/low-res preview first, charge on clean HD/export.**
- **Feed-Forward 3D Foundation Models (Phase 2 relevance)**:
  - **VGGT**, **MASt3R**, and **Depth Anything 3** now predict uncalibrated video camera poses + dense depth/point clouds in a single pass — potential future upgrade for `video-to-scene/tools/match_camera.py`.
  - **Blender MCP** (`mcp-for-blender`) enables direct live-viewport control across AI agents (not Claude-exclusive).
  - **Blender 5.2 LTS** maintains stable Python API compatibility (minor glTF Draco/vertex-color maintenance fixes).
- **Why RealPhone Lab Wins Phase 1**:
  - Opposite unit economics of generative AI: **CPU-only (<\$0.02/video, <\$0.002/photo)**, deterministic (zero hallucinated hands/geometry), instant gratification, built-in freemium funnel (`audit` → watermarked preview → Stars HD export), legally clean MIT code, and testable 100% locally today on this exact Windows machine.
