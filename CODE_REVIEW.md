# Upstream Repository Code Review: `garycaogan/gary-hometown-3d`

**Audited Commit**: `e1b3d5e`  
**Audit Date**: 2026-12-27  
**Environment**: Windows 11, PowerShell 5.1, Python 3.12, Blender 5.2, NVIDIA GeForce GTX 850M (4 GB VRAM)  
**Method**: `python -m compileall -q .` (passed, exit `0`) + manual audit of launch scripts, `post/`, `review/tools/`, `video-to-scene/tools/`, and licensing docs.

---

## Executive Summary

The upstream repo is an **exceptionally strong engineering artifact** (procedural Blender 5.2 scenes, physics-inspired smartphone camera pipeline `post/phone.py`, 52-photo quantitative Lab/edge ruler `review/photo_stats.csv`, spatial audio mixer, distributed Vertex AI T4 render farm, and `video-to-scene` camera solver + glTF exporter). Every `.py` file compiles cleanly with zero syntax errors.

However, **Windows compatibility, commercial SDR ergonomics, documentation language coverage, and web/engine integration have clear gaps** — all listed below with exact file locations and fix status in this fork.

---

## Findings & Fixes

| Severity | File | Issue | Fix in This Fork |
| --- | --- | --- | --- |
| **High** | `bl`, `video-to-scene/v2s` | Bash-only launchers using `/tmp`, `nice -n 5`, `grep`, `mktemp`, and macOS Blender paths; fail natively on Windows PowerShell/CMD | Added cross-platform Python launchers [`bl.py`](bl.py) and [`v2s.py`](v2s.py) with automatic Blender 5.2 detection on Windows/macOS/Linux and `tempfile` locking |
| **High** | `review/tools/stats.py:6`, `summary.py:3`, `edge_ratio.py:4` | `.rsplit('/review/', 1)[0]` fails on Windows backslash paths, breaking module imports and CSV paths | Replaced with `Path(__file__).resolve().parents[2]` (cross-platform) |
| **High** | `post/phone.py:15` | Unconditional top-level `import OpenEXR` blocks SDR workflows when native OpenEXR bindings are not installed; only reads linear `.exr` | Kept `post/phone.py` untouched for backwards compatibility; built standalone [`realphone/`](realphone/) with lazy `OpenEXR` import and SDR JPG/PNG/WebP + MP4 ingest |
| **Medium** | `video-to-scene/tools/match_camera.py:30-35,112-135` | Uses raw `sys.argv` instead of `argparse`; crashes with `AttributeError` when `cv2.imread` returns `None`; `--draw` omits point labels; non-ASCII Windows paths fail in `cv2.imread` | Added `argparse`, safe non-ASCII image loading + explicit error on missing file, and point labels on `--draw` output |
| **Medium** | `post/README.md:101` | Broken reference to `review/NOTES.md` (actual file is `review/真照片尺子.md`) | Updated link to `../review/真照片尺子.md` |
| **Medium** | `review/tools/stats.py:9`, `hue.py:4`, `ratio.py:3`, `edge_ratio.py:7` | `cv2.imread` / `cv2.imwrite` can fail silently on non-ASCII Windows paths (Cyrillic/Chinese) | `realphone/io_utils.py` uses Pillow + `np.fromfile`/`cv2.imencode`; `stats.py` updated to use Unicode-safe loading |
| **Low** | `video-to-scene/tools/export.py` | Exports `cafe.glb` (60 MB, ~540 MB BC7 VRAM est.) without Draco/Meshopt/KTX2 compression; upstream has not tested it in a web/game engine | Documented in roadmap (`specs/001-realphone-mvp/tasks.md` T025) |
| **Low** | `review/tools/stats.py:15` | `hf`/`flat`/`S50` metrics work well, but lack localized structured reports or reference envelopes for non-Blender users | Wrapped into `realphone/audit.py` + `realphone/data/photo_envelopes.json` (derived verbatim from `review/photo_stats.csv`) |
| **Doc Gap** | Repository-wide | 90% of engineering docs are Chinese-only; zero Russian docs | Added bilingual `README.md` (EN/RU hub), `README.ru.md`, `README.en.md`, `docs/ru/`, `docs/en/`, preserving upstream `README.zh.md` + CC BY 4.0 attribution |
| **CI Gap** | Repository-wide | No automated test suite or GitHub Actions CI | Added `tests/` (`pytest`) and `.github/workflows/ci.yml` covering Python compilation, tests, and Astro site build |

---

## License Verification (Commercial Readiness)

- **Code** (`.py`, `.sh`, `.c`, `bl`, `v2s`, `Dockerfile`): **MIT** (`LICENSE`, `Copyright (c) 2026 Gary (曹淦)`). Safe for commercial SaaS/bot extraction with copyright notice preserved.
- **Scenes, Textures, Docs, Images, Coordinate Tables**: **CC BY 4.0** (`LICENSE-场景和文档.md`). Commercial/modified derivatives permitted **with attribution** (`«江南老家，Gary 曹淦»` / `«照着 AI 视频建三维，Gary 曹淦»`) and link to `https://github.com/garycaogan/gary-hometown-3d`.
- **Audio & Reference Photos**: Not committed in upstream repo (`audio/sources.csv` and `review/photo_sources.csv` link to sources only). Keep that strict hygiene.
- **Privacy & Security Check**: Zero secrets committed; `cloud/config.env` is gitignored via `config.env.example`. Note: `realphone` video calls `ffmpeg` strictly via argv lists (no `shell=True`).

---

## Notable Open Creative Defects (Upstream Blind Test)

From `docs/我们做的调整.md` (all still open if anyone extends the 3D scenes):
- Old Home: legs/shoes look floating at 16–18s; rake near firewood looks spider-like at 28s; dark ring above hanging clothes; stiff shadow pose at 37s; static floral quilt; overly curated props; unfinished rear/gable walls; no humans.
- Internet Café (`video-to-scene`): flat poster silhouettes; overly uniform red chairs; flat exterior street image; blown-out screens in late-night lighting.
