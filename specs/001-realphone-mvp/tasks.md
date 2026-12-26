# Tasks: RealPhone Lab (MVP + Bilingual Windows Fork)

**Input**: Design documents in `specs/001-realphone-mvp/` (`spec.md`, `plan.md`, `research.md`)

**Format**: `[ID] [P?] [Story] Description` — strict TDD (write failing test → verify fail → implement → verify pass → commit).

---

## Phase 1: Setup & Test Harness

- [ ] T001 Create package directories (`realphone/`, `realphone/presets/`, `realphone/data/`, `bot/`, `tests/`, `docs/ru/`, `docs/en/`) and verify `pytest` is available (install into `.venv` or dev env if missing; keep `requirements-realphone.txt` lean without `OpenEXR`).
- [ ] T002 Add `realphone/__init__.py` (MIT header preserving `Copyright (c) 2026 Gary (曹淦)` + version `0.1.0`) and `tests/conftest.py` with reusable synthetic image fixtures (gradient, noisy dark corridor, oversaturated synthetic, RGBA, grayscale, 32×32 tiny, pure black, pure white).

---

## Phase 2: Phase 0 — Bilingual Docs, Cross-Platform Launchers & Upstream Fixes [US5]

**Goal**: Make the fork immediately usable on Windows/macOS/Linux in RU/EN with CC BY 4.0 attribution intact and verified upstream bugs fixed.

- [ ] T003 [P] [US5] Write failing tests in `tests/test_launchers_and_fixes.py` covering:
  - `bl.py --help` and `v2s.py --help` exit `0` + Blender 5.2 Windows path discovery helper
  - `review/tools/stats.py` running on `docs/images/v2s_side.jpg` without path-split crash on Windows
  - `video-to-scene/tools/match_camera.py` clean non-zero error on missing image path, `--help` via `argparse`, and `--draw` creating labeled JPEG
- [ ] T004 [P] [US5] Implement `bl.py` and `v2s.py` cross-platform launchers using `pathlib`, `tempfile.gettempdir()` lock, automatic Blender 5.2 lookup across Windows (`C:\Program Files\Blender Foundation\Blender*\blender.exe`), macOS, and Linux `PATH`.
- [ ] T005 [P] [US5] Fix Windows path split in `review/tools/stats.py` and `review/tools/summary.py` (`Path(__file__).resolve().parents[2]`), fix broken link in `post/README.md` (`review/NOTES.md` → `review/真照片尺子.md`), and add `argparse` + missing-image guard + point name labels on `--draw` in `video-to-scene/tools/match_camera.py`.
- [ ] T006 [US5] Run `pytest tests/test_launchers_and_fixes.py -v` and smoke-test `python video-to-scene/tools/match_camera.py video-to-scene/examples/cafe_match.json --draw scratch_match.jpg` (delete scratch file after check).
- [ ] T007 [P] [US5] Preserve original Chinese README as `README.zh.md`; update `README.md` (bilingual EN/RU navigator hub), `README.en.md`, and add `README.ru.md` plus core translated docs in `docs/ru/` and `docs/en/` (Adjustments summary, Photo Ruler highlights, RealPhone Lab quickstart) — preserving exact MIT + CC BY 4.0 attributions to Gary 曹淦 and upstream links.
- [ ] T008 [US5] Verify all relative Markdown links exist and commit Phase 0 (`bl.py`, `v2s.py`, bug fixes, docs, tests).

**Checkpoint**: Fork runs cleanly on Windows PowerShell 5.1 with full RU/EN docs.

---

## Phase 3: Foundational RealPhone I/O & Presets [US1, US2]

- [ ] T009 [P] [US1] Write failing tests in `tests/test_io_and_presets.py`:
  - `load_sdr_rgb` handles JPEG, PNG, RGBA, grayscale, EXIF Orientation `6`, and **Cyrillic Windows paths**
  - `clamp_max_edge` downscales 4000×3000 to ≤ 2560 preserving aspect ratio and even dimensions
  - `save_sdr_rgb` writes valid JPEG/PNG to non-ASCII paths and supports `recompress_passes`
  - `load_presets()` loads all 6 presets, validates required keys + `name_ru`/`name_en`/`desc_ru`/`desc_en`
  - Importing `realphone` succeeds when `OpenEXR` import is blocked (`sys.modules['OpenEXR'] = None`)
- [ ] T010 [US1] Implement `realphone/io_utils.py` (`load_sdr_rgb`, `save_sdr_rgb`, `read_exr_lazy`, `clamp_and_make_even`, `apply_watermark`, `make_compare_sheet`) and `realphone/presets.py` + 6 JSON presets under `realphone/presets/` (`iphone14_day`, `pixel8_walk`, `night_corridor`, `messenger_2x`, `old_android`, `subtle_raw`).
- [ ] T011 [US1] Run `pytest tests/test_io_and_presets.py -v` and confirm PASS.

---

## Phase 4: User Story 1 — SDR Photo → Real Phone Engine (Priority: P1 🎯 MVP)

**Goal**: Physically grounded smartphone camera rendering pipeline for SDR photos & EXR frames.

**Independent Test**: `python -m realphone photo docs/images/v2s_side.jpg out.jpg --preset iphone14_day --compare cmp.jpg` produces crisp realistic output + comparison image in ≤ 3s CPU.

- [ ] T012 [US1] Write failing tests in `tests/test_pipeline.py`:
  - `process_sdr_array(img_u8, preset, seed=42, strength=1.0)` preserves shape/dtype `uint8`, is deterministic for fixed `seed`, differs across different `seed` or presets
  - `strength=0.0` returns output virtually identical to input (no unintended shift)
  - `night_corridor` increases shadow noise variance and lifts black floor (`min > 0`) on dark flat patch
  - `messenger_2x` produces softer high-frequency edges + JPEG re-compression signature
  - Handles pure black, pure white, `32×32`, non-even `311×217` without NaN/Inf/exception
  - `ev` offset brightens/darkens monotonically
- [ ] T013 [US1] Implement `realphone/pipeline.py` (`srgb_to_linear`, `linear_to_srgb`, `PhoneProcessor`, `process_sdr_array`, `process_photo_file`, `process_exr_file`) porting MIT math from `post/phone.py` with clean Copyright attribution header and safe `OpenEXR`-free SDR scaling.
- [ ] T014 [US1] Run `pytest tests/test_pipeline.py -v` and verify PASS.

---

## Phase 5: User Story 2 — Quantitative Realism Audit (Priority: P1 🎯 MVP)

**Goal**: Instant objective image ruler built from upstream's 52-photo CSV stats with localized RU/EN tips and preset recommendation.

**Independent Test**: `python -m realphone audit docs/images/v2s_side.jpg --lang ru --json` outputs valid JSON with `realism_score`, `metrics`, `issues[]`, and `recommended_preset` in ≤ 0.5s.

- [ ] T015 [US2] Generate `realphone/data/photo_envelopes.json` deterministically from `review/photo_stats.csv` via a short helper script (document exact category counts & quantile ranges).
- [ ] T016 [US2] Write failing tests in `tests/test_audit.py`:
  - `audit_image(img_u8, scene='auto', lang='ru')` returns all keys (`realism_score`, `scene_profile`, `metrics`, `issues`, `recommended_preset`)
  - Pure black, pure white, grayscale-derived RGB, and `32×32` images return finite values without ZeroDivision
  - Oversaturated zero-black synthetic image scores strictly lower than natural photo sample (`docs/images/v2s_side.jpg`) and recommends a corrective preset
  - Switching `lang='ru'` vs `lang='en'` keeps `realism_score` and `metrics` identical while localizing messages
- [ ] T017 [US2] Implement `realphone/audit.py` (`compute_stats`, `audit_image`, `audit_file`, `format_report`) and wire CLI subcommands `photo`, `audit`, `presets`, `exr` in `realphone/__main__.py`.
- [ ] T018 [US2] Run `pytest tests/test_audit.py -v` + CLI smoke tests (visually inspect generated before/after comparison JPEG via `read_file`!). Commit Phase 1 core (`realphone/` + tests).

**Checkpoint**: Working, visually verified, monetizable core engine (`photo` + `audit` + 6 presets) ready for CLI, API, or Bot!

---

## Phase 6: User Story 3 — Short Video Pipeline (Priority: P2)

**Goal**: Process short MP4/MOV/WebM clips with consistent temporal phone noise, audio passthrough, and phone-encoder double H.264 pass.

**Independent Test**: Process a 2s 480×270 test MP4 (with and without audio) and verify output with `ffprobe`.

- [ ] T019 [US3] Write failing tests in `tests/test_video.py` (using `ffmpeg`-synthesized 2s clip with audio, 2s silent clip, and 20s clip exceeding `--max-sec 15`):
  - Output is valid `h264`/`yuv420p`/`bt709` MP4 with audio preserved when input has audio
  - Silent clip succeeds cleanly without stream-mapping errors
  - Over-limit duration raises `VideoLimitError` before frame processing
  - `ffmpeg` invoked via argv list only (no `shell=True`)
- [ ] T020 [US3] Implement `realphone/video.py` (`probe_video`, `process_video_file`) and add `video` subcommand to `realphone/__main__.py`.
- [ ] T021 [US3] Run `pytest tests/test_video.py -v`, verify timing and output MP4 via `ffprobe`, and commit.

---

## Phase 7: User Story 4 — Telegram Bot Ready-to-Deploy Core (Priority: P2)

**Goal**: Offline-tested commercial bot backend (SQLite ledger, idempotent Stars credits, RU/EN copy, TTL temp cleanup, thin `aiogram 3` app).

**Independent Test**: Full `pytest tests/test_bot_ledger_and_service.py` passes offline with zero Telegram token.

- [ ] T022 [US4] Write failing tests in `tests/test_bot_ledger_and_service.py`:
  - First-time user gets signup bonus + language preference (`ru`/`en`)
  - Free audit + watermarked preview costs `0` credits
  - Paid HD photo deducts credits atomically; insufficient balance raises `InsufficientCreditsError`
  - Failed job triggers automatic atomic refund and removes temp files
  - Duplicate `telegram_payment_charge_id` grants Stars pack credits **exactly once**
  - Expired temp directory sweep cleans stale job folders safely
- [ ] T023 [US4] Implement `bot/config.py`, `bot/ledger.py`, `bot/i18n.py`, `bot/service.py`, `bot/app.py`, `bot/.env.example`, and `bot/README.md` (setup & Stars config instructions in RU/EN).
- [ ] T024 [US4] Run full `pytest -v` suite across all modules, confirm clean `git status`, inspect diff, commit, and push to `origin` (`homgorn/gary-hometown-3d-example`).

---

## Phase 8: Post-MVP Backlog (After First 50 Bot Users Validate Demand)

- [ ] T025 Interactive Three.js Web Viewer (`viewer/`) loading `cafe.glb` + `cafe.lights.json` with day/night toggle, WASD/Orbit, deployed to GitHub Pages as showcase funnel.
- [ ] T026 Single-file HTML Point-Picker for `video-to-scene/tools/match_camera.py` (click frame → emit `match.json` + live overlay).
- [ ] T027 Smartphone mic spatial/AGC audio filter extracted from `audio/` for video clips.
- [ ] T028 FastAPI web micro-SaaS + Stripe/YooKassa checkout alongside Telegram Stars.
- [ ] T029 Optional cloud GPU backend adapters (RunPod / Vast.ai) for `video-to-scene/` & `cloud/`.

---

## Dependencies & Execution Order

```text
Setup (T001-T002)
  ├── Phase 0: Docs + Windows Launchers + Bug Fixes [US5] (T003-T008)  [parallelizable]
  └── Phase 3: RealPhone I/O & Presets (T009-T011)
        ├── Phase 4: Photo Engine [US1] (T012-T014)
        ├── Phase 5: Realism Audit [US2] (T015-T018)
        └── (after T014) Phase 6: Video Engine [US3] (T019-T021)
              └── Phase 7: Telegram Bot Core [US4] (T022-T024)
```

## Notes

- Heavy files (`*.blend`, `*.glb`, `*.zip`, test `.mp4` outputs) are NEVER committed.
- Visual verification of generated before/after comparison images is mandatory before closing Phase 4/5.
- Every commit stages explicit file paths (`git add <paths>`), never `git add -A`.
