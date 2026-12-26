# Implementation Plan: RealPhone Lab (Anti-AI Camera Look + Realism Audit + Bilingual Windows Fork)

**Branch**: `001-realphone-mvp` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-realphone-mvp/spec.md`

---

## Summary

Extract the highest-margin, CPU-only, MIT-licensed assets from `garycaogan/gary-hometown-3d` (`post/phone.py`, `post/params.json`, and `review/tools/stats.py` + `review/photo_stats.csv` reference envelopes) into a standalone, commercially clean Python library + CLI (`realphone/`), expand it beyond linear `.exr` to support **SDR photos (JPG/PNG/WebP)** and **short videos (MP4/MOV/WebM)** with **6 calibrated presets**, **quantitative RU/EN Realism Audit reports**, and a **Telegram-bot-ready credit/job core (`bot/`)**. In parallel, make the fork itself immediately useful on Windows/macOS/Linux with bilingual RU/EN docs (keeping CC BY 4.0 attribution and Chinese originals intact), Python launchers (`bl.py`, `v2s.py`), and verified bug fixes.

## Technical Context

- **Language/Version**: Python 3.10+ (verified locally on Python 3.12.x, Windows 11 PowerShell 5.1)
- **Primary Dependencies (Core `realphone/`)**: `numpy>=1.24`, `scipy>=1.12`, `opencv-python-headless>=4.8`, `Pillow>=10` (already installed locally!). Optional: `OpenEXR>=3.3` (lazy import for `.exr`), `ffmpeg` (already installed locally for video mode).
- **Bot / API Dependencies (Phase 1b optional extra)**: `aiogram>=3.15` (not required to run/test `realphone` core or SQLite ledger!).
- **Storage**: Ephemeral temp files for media processing (deleted via `finally` + TTL sweep); stdlib `sqlite3` for `CreditLedger` / `RenderJob` / user locale state in `bot/`.
- **Testing**: `pytest` (run offline with synthetic fixtures + repo's `docs/images/v2s_side.jpg`).
- **Target Platform**: Windows 10/11, Linux server (Docker/VPS for TG bot), macOS.
- **Project Type**: Python library + CLI (`realphone/`) + cross-platform repo launchers (`bl.py`, `v2s.py`) + decoupled Telegram bot layer (`bot/`).
- **Performance Goals**: 1080p SDR photo ≤ 3s warm CPU; 1080p audit ≤ 0.5s CPU; 2s 480×270 clip ≤ 15s CPU.
- **Constraints**: Zero mandatory GPU; zero `OpenEXR` crash on SDR commands; Unicode/non-ASCII Windows path safety; UTF-8 without BOM everywhere; zero heavy binaries committed to git.
- **Scale/Scope**: Single-VPS CPU worker handles ~1,000–5,000 photos/day easily (~2–4 vCPU, 2–4 GB RAM) before any queue/Redis scaling is needed.

## Constitution Check

| Principle | Status | Notes |
| --- | --- | --- |
| I. Library-First | PASS | `realphone/` has zero Telegram/Blender/FastAPI imports. |
| II. CLI & JSON Contract | PASS | `python -m realphone {photo,video,audit,presets,exr}` with `--json` and exit codes. |
| III. Test-First (TDD) | PASS | `tests/` written first per task, synthetic + fixture tests. |
| IV. Cross-Platform Hygiene | PASS | `pathlib`, `tempfile`, Pillow/imdecode for non-ASCII Windows paths; `bl.py` & `v2s.py`. |
| V. MIT / CC BY 4.0 Attribution | PASS | Original Gary 曹淦 copyright kept in MIT modules; CC BY 4.0 link & names in RU/EN/ZH READMEs. Creative positioning only. |
| VI. CPU-First & Privacy | PASS | Pure NumPy/OpenCV/ffmpeg CPU pipeline; ephemeral temp dirs with TTL cleanup. |
| VII. Bilingual RU + EN | PASS | Locale dicts for audit, presets, CLI tips, bot UI, and `README.md`/`README.ru.md`/`README.en.md`/`README.zh.md`. |
| VIII. Honest Metrics | PASS | Benchmark outputs measured directly; `realism_score` documented as heuristic distance to 52-photo ruler, NOT forensic AI detection. |

No Constitution violations require justification.

## Architectural Design Key Decisions

1. **Non-Destructive Reuse of Upstream `post/phone.py` vs Clean Port**:
   - Upstream `post/phone.py` executes `import OpenEXR` unconditionally at module top level (line 15), and binds default params to `../scene/camera.json`.
   - **Decision**: Keep `post/phone.py` **untouched** (100% backwards-compatible for Blender EXR users) and build `realphone/pipeline.py` as a clean, refactored, MIT-attributed module that implements the exact optical/sensor/NR/LTM/tone/sharpen math using lazy `OpenEXR` import only in `read_exr()`.
2. **SDR → Linear Scene Mapping (The Key Breakthrough)**:
   - Regular JPG/PNG photos are display-referred sRGB `[0..1]`, NOT linear scene HDR `[0..65504]`.
   - **Decision**: Convert via `EXIF transpose → RGB float32 → inverse sRGB (piecewise IEC 61966-2-1) → scale luminance to scene-neutral anchor (0.18 mid-grey) with subtle highlight roll-off shoulder` so `glare`, `sensor` shot noise, `NR`, `LTM`, `tone`, and `sharpen` operate physically without blowing highlights or crushing shadows. Default `ev=0.0` (preset-adjustable) plus gentle `--strength` linear blend back toward original SDR for safe subtlety.
3. **Reference Envelope Snapshot for `realphone audit`**:
   - Pre-compute exact min / p25 / median / p75 / max envelopes per photo category directly from `review/photo_stats.csv` into `realphone/data/photo_envelopes.json` via a reproducible script (no invented numbers!).
   - Categories map cleanly: `indoor_hall`, `indoor_kitchen`, `doorway_backlight`, `outdoor_yard`, `ground_closeup`, `foliage_backlight`, `facade`, `wood_door`, and `auto` (picks nearest category by luminance/saturation/dark-share or uses aggregate envelope).
4. **Windows-Safe Image I/O**:
   - OpenCV `cv2.imread`/`cv2.imwrite` fails silently on Windows paths containing Cyrillic or Chinese characters.
   - **Decision**: `realphone/io_utils.py` reads/writes via `Pillow` (`ImageOps.exif_transpose`) for SDR images and `np.fromfile` / `cv2.imencode` only where JPEG quality/subsampling matters (e.g., exact messenger re-compression pass).
5. **Safe `ffmpeg` Invocation & Video Mode**:
   - Pass explicit argv list (never `shell=True`), stream raw BGR24 frames via `stdin`/`stdout` pipes (`-f rawvideo`), probe metadata via `ffprobe -of json`, enforce `max_sec` and `max_px` BEFORE decoding, copy/transcode audio only if an audio stream exists, emit `yuv420p` + `bt709` + `+faststart`.

## Project Structure

```text
gary-hometown-3d/
├── .specify/                        # GitHub Spec Kit config & constitution.md
├── specs/001-realphone-mvp/         # spec.md, plan.md, tasks.md, research.md
├── realphone/                       # NEW — Standalone MIT-licensed commercial core
│   ├── __init__.py
│   ├── __main__.py                  # CLI: photo | video | audit | presets | exr
│   ├── io_utils.py                  # Windows-safe SDR/EXR I/O, EXIF, watermark, compare
│   ├── presets.py                   # Preset loader + validation + RU/EN metadata
│   ├── presets/                     # 6 calibrated JSON profiles
│   │   ├── iphone14_day.json
│   │   ├── pixel8_walk.json
│   │   ├── night_corridor.json
│   │   ├── messenger_2x.json
│   │   ├── old_android.json
│   │   └── subtle_raw.json
│   ├── pipeline.py                  # Phone optics/sensor/NR/LTM/tone/sharpen/recompress
│   ├── audit.py                     # Lab/HSV/edge/sharpness ruler + RU/EN issue report
│   ├── data/
│   │   └── photo_envelopes.json     # Generated directly from review/photo_stats.csv
│   └── video.py                     # ffprobe/ffmpeg streaming video pipeline
├── bot/                             # Phase 1b — Thin Telegram Bot adapter (offline-testable)
│   ├── __init__.py
│   ├── config.py                    # Env config (token, TTL, pricing, Stars packs)
│   ├── ledger.py                    # SQLite user prefs, idempotent Stars credits, job log
│   ├── i18n.py                      # RU / EN bot copy
│   ├── service.py                   # Orchestrates free audit, preview, paid HD/video, cleanup
│   └── app.py                       # aiogram 3 handlers (optional runtime dep)
├── tests/                           # Offline pytest suite (no GPU, no Blender, no OpenEXR)
│   ├── conftest.py
│   ├── test_io_and_presets.py
│   ├── test_pipeline.py
│   ├── test_audit.py
│   ├── test_video.py
│   ├── test_launchers_and_fixes.py
│   └── test_bot_ledger_and_service.py
├── bl.py                            # NEW — Cross-platform launcher replacing bash-only `bl`
├── v2s.py                           # NEW — Cross-platform launcher replacing bash-only `v2s`
├── README.md                        # Updated EN/RU bilingual landing hub (+ link to README.zh.md)
├── README.en.md                     # Updated EN guide (upstream + Windows + RealPhone Lab)
├── README.ru.md                     # NEW — Complete RU guide + attribution
├── README.zh.md                     # Preserved upstream Chinese README
├── docs/ru/                         # Translated key RU engineering guides (with attribution)
├── docs/en/                         # Translated key EN engineering guides (with attribution)
├── post/README.md                   # Fixed broken link: review/NOTES.md -> review/真照片尺子.md
├── review/tools/stats.py            # Fixed Windows path split
├── review/tools/summary.py          # Fixed Windows path split
└── video-to-scene/tools/match_camera.py  # argparse + missing-image guard + point labels
```

## Review Focus (Top 5 Edge Cases That Bite Real Users)

1. **Non-ASCII / Cyrillic / Chinese Windows file paths** (`cv2.imread` silently returns `None`) → pinned by `test_io_and_presets.py` using temp dir with Cyrillic filename.
2. **Pure black / pure white / grayscale / RGBA / tiny (32×32) images** (divide-by-zero, `m.any()==False`, mismatched channel count) → pinned by `test_pipeline.py` & `test_audit.py`.
3. **Missing `OpenEXR` package when running SDR photo/video/audit** → pinned by verifying `realphone` imports cleanly even if `OpenEXR` is blocked via `monkeypatch`.
4. **Silent videos & videos exceeding `--max-sec`** (ffmpeg fails mapping missing audio, or OOM on huge videos) → pinned by `test_video.py` using real ffmpeg-generated test clips.
5. **Duplicate Telegram Stars charge IDs & failed paid job refund** (double-grant or lost user credits) → pinned by `test_bot_ledger_and_service.py`.

## Delivery Phases

- **Phase 0 (Foundation & Fork Polish)**: `bl.py`, `v2s.py`, verified upstream bug fixes (`post/README.md`, `review/tools/*.py`, `match_camera.py`), RU/EN docs + preserved `README.zh.md` + CC BY 4.0 attribution.
- **Phase 1 (RealPhone Core MVP)**: `realphone/` package, 6 presets, `photo_envelopes.json`, SDR photo + audit + video CLI, visual verification of real before/after renders.
- **Phase 1b (Telegram Bot Ready-to-Deploy Core)**: `bot/` SQLite ledger, RU/EN copy, job service with TTL cleanup & watermarked preview, `aiogram 3` entrypoint + `.env.example` + deployment note (ready to plug in BotFather token).
- **Phase 2 (Post-Validation, NOT in first commit)**: Web landing + FastAPI worker + **interactive Three.js `cafe.glb` + `cafe.lights.json` viewer on GitHub Pages** + `match_camera` HTML point-picker + optional `audio/` smartphone mic filter for videos.

## Complexity Tracking

No Constitution violations. `bot/app.py` isolates `aiogram` cleanly so core tests never depend on network or bot dependencies.
