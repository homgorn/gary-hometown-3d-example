# Feature Specification: RealPhone Lab (Anti-AI Camera Look + Realism Audit MVP)

**Feature Branch**: `001-realphone-mvp`

**Created**: 2026-12-27

**Status**: Draft (awaiting user review)

**Input**: User request: *"для чего делаю - свой инструмент, но в сас или бота тг, зарабатывать. думать надо. первый заход решай сам. сначала план наверное надо по SDD spec kit?"*

---

## Strategic Verdict: Why This Product First

Analysis of all four reusable engines inside `garycaogan/gary-hometown-3d` (full breakdown in [research.md](research.md)):

| Product Option | Upstream Engine | Compute / Cost per Job | Target Buyer | Monetization Speed & Margin | Verdict |
| --- | --- | --- | --- | --- | --- |
| **1. RealPhone Lab (Photo/Video → Real Phone Look)** | `post/phone.py` + `post/params.json` | **CPU only**, ~0.3–1.5s/photo, ~15–45s/5s clip (**~\$0.001–\$0.02**) | AI creators (Flux/Midjourney/Kling/Veo/Sora), UGC marketers, SMM, 3D artists, e-commerce | **Fastest**, **85–95% gross margin**, repeat weekly usage, viral before/after | **Phase 1 🎯 (Build Now)** |
| **2. Realism Audit ("Photo Ruler" Fake-Meter)** | `review/tools/stats.py` + `review/真照片尺子.md` | **CPU only**, <0.2s/photo (**<\$0.0005**) | Same users + Blender/Unreal artists | **Free lead magnet** inside bot/web → converts to Option 1 | **Phase 1 🎯 (Bundle with #1)** |
| **3. Video-to-Scene Studio + Web 3D Viewer** | `video-to-scene/` (`match_camera.py`, `export.py`, `cafe.glb`) | Light CPU + manual/AI picking; full 3D rebuild needs GPU | Real estate, indie games, film pre-vis | Higher ticket (\$29–\$99/project), slower sales, heavy QA | **Phase 2 (Showcase / B2B Funnel)** |
| **4. Full Procedural 3D / Explosion VFX SaaS** | `scene/`, `cloud/`, `boom/` | **Cloud T4 GPU**, \$11–\$34 per 46s clip + Warp sim | Film/VFX studios | High burn, high retry churn, solo-dev trap | **Skip for MVP** |

**Core Product Loop (Telegram Bot + future Web Micro-SaaS)**:
1. User uploads an overly clean AI image, AI video clip, or 3D render.
2. Bot returns a **FREE instant Realism Audit** (numerical Lab/shadow/saturation/sharpness score + 3 concise RU/EN issues) **plus** a low-res/watermarked before/after preview.
3. User picks a camera preset (e.g., *iPhone 14 Pro Daylight*, *Pixel 8 Walk*, *Dim Corridor / High ISO*, *Messenger Forwarded 2×*, *Old Budget Android*, *Subtle Clean Film*).
4. Paid HD/video export via **Telegram Stars** / credit pack (SaaS later: Stripe / YooKassa / LemonSqueezy).

**Proposed Pricing Hypothesis (validate with first 50 users)**:
- **Free Tier**: Unlimited Realism Audit scores + 3 watermarked/720p photo previews/day (eliminates "wasted credit" frustration!).
- **Starter Pack**: 25 HD photos or 5 short clips → ~\$3–\$5 (Telegram Stars equivalent ~150–250 ⭐).
- **Creator Pack / Monthly**: 200 photos or 30 clips (up to 15s, 1080p) → ~\$12–\$19/mo.
- **Agency / API (Phase 2)**: Bulk ZIP / API access at ~\$49–\$99/mo.

*(Ethical & policy boundary: position explicitly for creative camera aesthetics, 3D render finishing, UGC ad production, and film/game look-dev — NOT for fraud, KYC/ID verification bypass, or deceptive news/impersonation.)*

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - SDR Photo to Realistic Smartphone Shot (Priority: P1 🎯 MVP)

A creator or 3D artist passes a regular `.jpg`, `.png`, or `.webp` image (NOT just linear `.exr`) into the `realphone` engine or CLI, selects a calibrated smartphone preset, and receives a natural-looking photo with lens softness/CA/vignette, controlled bloom, ISO-calibrated sensor noise, denoise smear, local tone mapping, black floor lift, sharpening halos, optional JPEG re-compression ("sent via messenger"), and an optional side-by-side before/after comparison image.

**Why this priority**: Upstream `post/phone.py` only accepts linear `.exr` files (limiting it to Blender/VFX pros). Adding SDR photo ingest immediately opens the 100× larger AI-creator, SMM, and e-commerce market on pure CPU with near-zero cost per image.

**Independent Test**: Run `python -m realphone photo input.jpg out.jpg --preset iphone14_day --compare compare.jpg` on any SDR photo without installing `OpenEXR` or Blender. Verify output dimensions, non-trivial pixel delta, deterministic output with fixed seed, valid JPEG/PNG output, and generated side-by-side image.

**Acceptance Scenarios**:

1. **Given** a valid SDR JPEG/PNG/WebP image and preset `iphone14_day`, **When** processed via CLI or Python API, **Then** the engine returns a valid output image matching requested resolution (or native aspect ratio), EXIF orientation applied correctly, and deterministic results for the same seed.
2. **Given** a synthetic ultra-clean gradient image with zero noise, **When** processed with `night_corridor` or `messenger_2x`, **Then** measurable shadow noise, black-floor lift (`> 0`), and gentle JPEG/softness degradation appear without NaN/clipping artifacts or channel corruption.
3. **Given** a user passes an `.exr` file (with `OpenEXR` installed), **When** running `realphone exr` or `post/phone.py`, **Then** linear HDR processing continues to work identically to upstream.
4. **Given** an unsupported/corrupt file, zero-byte file, or oversized image (e.g., 12000×12000), **When** submitted, **Then** the engine rejects cleanly with a structured RU/EN error code and exits non-zero without crashing or exhausting RAM.

---

### User Story 2 - Quantitative Realism Audit ("Photo Ruler") (Priority: P1 🎯 MVP)

A user submits any photo (AI render, Blender frame, or real shot) and gets a structured **Realism Audit Report** (JSON + localized RU/EN summary) comparing measurable statistics against real-photo ranges from `review/photo_stats.csv` / `review/真照片尺子.md`: dead-white % (`>=250`), near-black % (`<40` and `<20`), luminance percentiles (`p5/p50/p95`), HSV saturation (`S50/S90`), Lab chroma & color cast (`a*`, `b*`), Laplacian sharpness (`hf50/hf90`), flat-block %, and Canny edge density %, plus a recommended `realphone` preset and concrete top-3 visual warnings.

**Why this priority**: Acts as the zero-cost **lead magnet** inside the Telegram bot and SaaS landing page, immediately demonstrating domain credibility ("not a random Instagram filter — measured against 52 real photos") and converting users straight into Story 1.

**Independent Test**: Run `python -m realphone audit docs/images/v2s_side.jpg --lang ru --json` on Windows without crashing (fixing the upstream `rsplit('/review/')` Windows path bug) and assert all metrics are finite, within valid mathematical bounds (`0..100` for percentages, `0..255` for `p5/p50/p95`), and include localized RU/EN recommendations.

**Acceptance Scenarios**:

1. **Given** an overly saturated, zero-black synthetic image, **When** audited with `--scene indoor` or `--scene auto`, **Then** the report flags saturation/black-level deviations and suggests a corrective preset (e.g., `night_corridor` or `pixel8_walk`).
2. **Given** `--lang ru` vs `--lang en`, **When** formatted as text or JSON, **Then** numeric scores are identical and human labels/tips switch cleanly to Russian or English.
3. **Given** a pure black, pure white, or tiny 16×16 image, **When** audited, **Then** it never divides by zero or throws on empty masks (`m.any() == False`).

---

### User Story 3 - Short Video → Realistic Smartphone Footage (Priority: P2)

A user passes a short MP4/MOV/WebM clip (default max 15s, max 1080p) and receives a processed video with consistent temporal grain/noise, subtle handheld micro-shake/shutter feel, optional subtle exposure breathing, realistic phone-encoder H.264 pass (`psy=0`, low refs, GOP=1s) + optional messenger re-encode pass, and original audio preserved (or lightly band-limited/AGC-styled in future).

**Why this priority**: UGC video ads (Kling/Sora/Veo/Runway clips) have far higher willingness to pay per render than still images, while remaining CPU-only and affordable for 5–15s clips.

**Independent Test**: Process a generated 2-second 480×270 24fps test MP4 with `ffmpeg` via `python -m realphone video clip.mp4 out.mp4 --preset messenger_2x`, verify valid output MP4, matching duration/audio stream presence, frame count tolerance, and size cap enforcement.

**Acceptance Scenarios**:

1. **Given** a 2s clip with audio and preset `pixel8_walk`, **When** processed, **Then** the output MP4 plays cleanly in standard browsers/Telegram (`yuv420p`, `bt709`, `+faststart`) and retains audio sync.
2. **Given** a clip longer than `--max-sec` (default 15s), **When** submitted, **Then** it fails fast with an explicit duration-limit error before decoding frames.
3. **Given** a clip missing audio, **When** processed, **Then** it succeeds cleanly without ffmpeg stream errors.

---

### User Story 4 - Telegram Bot MVP + Monetization Hooks (Priority: P2)

A user opens the Telegram bot (`/start`), chooses language (`RU` / `EN`), sends a photo or short video, receives a free Realism Audit + watermarked preview with inline preset buttons, and can unlock clean HD photo / video exports using a credit balance backed by SQLite (with Telegram Stars payment handlers cleanly wired behind config flags so tests run offline without live tokens).

**Why this priority**: Telegram is the lowest-friction distribution channel for RU/CIS and indie AI creators (zero landing-page signup friction, native Stars payments, instant mobile media sharing).

**Independent Test**: Unit-test bot state machine, credit deduction/refund on job failure, TTL temp-file cleanup, preset callback routing, and Telegram Stars pre-checkout/successful-payment idempotency with mocked Telegram updates.

**Acceptance Scenarios**:

1. **Given** a new user running `/start`, **When** they upload a photo, **Then** they receive an audit score + watermarked preview and consume `0` paid credits.
2. **Given** a user with `0` credits tapping `HD Export`, **When** handled, **Then** the bot shows Telegram Stars / pack options without running the full job.
3. **Given** a paid job fails mid-processing, **When** exception handling finishes, **Then** the deducted credit is atomically refunded and temporary files are removed.
4. **Given** the same `telegram_payment_charge_id` arrives twice, **When** processed, **Then** credits are granted exactly once (idempotency).

---

### User Story 5 - Bilingual Fork (RU/EN) + Cross-Platform Windows Launchers & Upstream Fixes (Priority: P3)

Anyone cloning `homgorn/gary-hometown-3d-example` on Windows, macOS, or Linux gets clear RU/EN docs (with CC BY 4.0 attribution intact), working cross-platform Python launchers (`bl.py`, `v2s.py` replacing Bash-only traps for Windows users), and fixes for verified upstream bugs (`post/README.md` broken link, `review/tools/stats.py` Windows path split, `match_camera.py` missing-image crash/`argparse`/point labels).

**Why this priority**: Turns the fork itself into a high-trust open-source storefront/magnet that drives GitHub stars, community contributors, and B2B leads to the paid tool.

**Independent Test**: Run `python bl.py --help`, `python v2s.py --help`, `python review/tools/stats.py docs/images/v2s_side.jpg`, and `python video-to-scene/tools/match_camera.py video-to-scene/examples/cafe_match.json --draw out/test_match.jpg` on Windows PowerShell 5.1; all exit `0` with expected outputs.

**Acceptance Scenarios**:

1. **Given** a clean Windows PowerShell environment with Blender 5.2 installed in `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`, **When** running `python bl.py --help` or auto-detection check, **Then** Blender is discovered automatically without setting `BLENDER`.
2. **Given** `match_camera.py` run with a non-existent image path, **When** executed, **Then** it exits non-zero with a clear message instead of `AttributeError: 'NoneType'`.
3. **Given** `README.md`, `README.ru.md`, `README.en.md`, and `README.zh.md`, **When** checking links and license notices, **Then** all relative links resolve and CC BY 4.0 attribution to Gary 曹淦 is preserved verbatim.

---

### User Story 6 - Web Showcase & Camera Point-Picker (Phase 2 Backlog, Priority: P3)

An interactive Three.js browser demo loading `cafe.glb` + `cafe.lights.json` from Releases (GitHub Pages) plus a single-file HTML point-picker that outputs `match.json` for `video-to-scene/tools/match_camera.py`.

*(Documented in roadmap; deferred out of Phase 1 implementation until RealPhone MVP validates demand.)*

---

### Edge Cases

- **EXIF Rotation & Alpha Channels**: Smartphone photos often carry EXIF Orientation tags (`6`, `8`, `3`) or RGBA/grayscale/CMYK modes; ingest MUST apply EXIF transpose and convert cleanly to RGB float32.
- **Very Small / Non-Even Dimensions**: OpenCV downsampling (`w//4`, `w//8`) and H.264 `yuv420p` require even width/height and safe minimum dimensions (pad or clamp minimum `64×64` for optical blur/LTM radii).
- **Large Images (OOM Protection)**: Clamp/downscale images exceeding `max_px` (default `2560` long edge for photo mode, `1280` for free preview) before allocating float32/Bank buffers.
- **Windows Paths & Unicode Filenames**: Paths containing spaces or Cyrillic/Chinese characters (`h:\susa ai 500\...`, `真照片尺子.md`) — `cv2.imread`/`cv2.imwrite` silently fail on non-ASCII paths on Windows! MUST use `np.fromfile` + `cv2.imdecode` / `cv2.imencode` + `.tofile()` (or Pillow I/O)!
- **Corrupt / Missing `ffmpeg` or `OpenEXR`**: SDR photo/audit commands MUST work with neither installed; video/encode commands emit a clear, actionable installation message.
- **Duplicate / Concurrent Bot Jobs & Cleanup**: Per-job isolated temp directories cleaned in `finally` blocks plus periodic TTL sweep on startup.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `realphone` MUST accept `.jpg`, `.jpeg`, `.png`, `.webp` inputs without requiring `OpenEXR` or Blender.
- **FR-002**: `realphone` MUST provide at least **6 named presets** stored as JSON (`realphone/presets/*.json`) matching the optical/sensor/NR/LTM/tone/sharpen/encode parameters derived from `post/params.json`, with localized RU and EN names/descriptions.
- **FR-003**: `realphone` MUST apply EXIF orientation correction, handle RGBA/grayscale/non-ASCII Windows paths safely, and enforce configurable `max_px` bounds.
- **FR-004**: `realphone` MUST support deterministic seeding (`--seed`) and optional intensity scaling (`--strength 0.0..1.0`) blending gently between original and processed output without clipping.
- **FR-005**: `realphone` MUST generate side-by-side before/after comparison images (`--compare`) and optional diagonal-corner subtle preview watermarks (`--watermark`).
- **FR-006**: `realphone audit` MUST compute objective image metrics (dead-white %, near-black % `<20` / `<40`, `p5/p50/p95`, HSV `S50/S90`, Lab `C`/`a*`/`b*`, Laplacian `hf50/hf90`, flat %, Canny edge %) and compare them against reference ranges derived from `review/photo_stats.csv` (embedded snapshot JSON so runtime has zero external file fragility).
- **FR-007**: `realphone audit` MUST emit both structured JSON (`realism_score 0..100`, `scene_profile`, `metrics`, `issues[]`, `recommended_preset`) and localized RU/EN text reports.
- **FR-008**: `realphone video` MUST process MP4/MOV/WebM clips up to `--max-sec` (default 15s), preserve audio when present via `ffmpeg`, enforce `yuv420p`/`bt709`/`+faststart`, and support optional double-pass messenger re-compression.
- **FR-009**: `realphone` MUST keep upstream `post/phone.py` functional for linear `.exr` rendering workflows.
- **FR-010**: Cross-platform launchers `bl.py` and `v2s.py` MUST locate Blender 5.2 automatically on Windows, macOS, and Linux, support `--help`, and implement file locking safely via `tempfile.gettempdir()`.
- **FR-011**: Bug fixes MUST cover `post/README.md` (`review/NOTES.md` → `review/真照片尺子.md`), `review/tools/stats.py` & `summary.py` (`Path(__file__).resolve().parents[2]`), and `video-to-scene/tools/match_camera.py` (`argparse`, missing-image error, point labels on `--draw`).
- **FR-012**: Documentation MUST include `README.md` (bilingual EN/RU navigator), `README.ru.md`, `README.en.md`, preserve `README.zh.md` (original Chinese), and maintain CC BY 4.0 + MIT attributions everywhere required.
- **FR-013** *(Phase 1b — Bot scaffold)*: `bot/` MUST implement SQLite-backed user accounts, idempotent credit ledger, atomic deduct/refund on job failure, TTL temp cleanup, RU/EN strings, and Telegram Stars payment handlers behind env-driven config.
- **FR-014**: User-facing copy, docs, and preset labels MUST NOT market fraud, deepfake deception, or verification bypass.
- **FR-015**: All `pytest` tests MUST run offline in CI/local Windows with zero network, zero GPU, and zero Blender requirement for `realphone` tests.

### Key Entities

- **`PresetConfig`**: Named JSON profile containing localized `name`/`description` (`ru`, `en`), target `scene_type`, `phone_params` (lens/glare/sensor/nr/ltm/tone/black/color/sharpen/encode), `default_ev`, `jpeg_quality`, `recompress_passes`.
- **`AuditReport`**: `scene_profile`, `metrics` dict, `realism_score` (0–100 heuristic distance to real-photo quantile envelopes — explicitly documented as a technical ruler, not a forensic detector), `issues` list (code, severity, metric, actual, target_range, message_ru, message_en), `recommended_preset`.
- **`RenderJob`**: `job_id`, `user_id`, `mode` (`audit|preview|photo|video`), `preset_id`, `strength`, `status` (`queued|running|done|failed`), `cost_credits`, `duration_ms`, `error_code`.
- **`CreditLedger`**: `tx_id`, `user_id`, `delta`, `reason` (`signup_bonus|stars_purchase|job_charge|job_refund|admin`), `external_charge_id` (unique constraint for idempotency), `created_at`.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `realphone photo` processes a 1920×1080 SDR JPEG on local CPU in **≤ 3 seconds** (warm) and **≤ 5 seconds** (cold CLI invocation).
- **SC-002**: `realphone audit` runs on a 1920×1080 image in **≤ 0.5 seconds** on CPU and produces finite, reproducible metrics across clean, real, pure-black, pure-white, and non-ASCII-path images.
- **SC-003**: `realphone video` processes a 2-second 480×270 24fps clip end-to-end with audio passthrough and passes `ffprobe` validation (`h264`, `yuv420p`, `bt709`).
- **SC-004**: 100% of unit & integration tests in `tests/` pass on Windows 11 + Python 3.12 without `OpenEXR` installed or GPU acceleration.
- **SC-005**: All repo launcher checks (`bl.py --help`, `v2s.py --help`), `match_camera.py`, and `review/tools/stats.py` pass on Windows PowerShell 5.1; all RU/EN docs contain valid relative links and intact CC BY 4.0 / MIT attribution.
- **SC-006 (Business Validation Gate before Phase 2 SaaS spend)**: 50 real test users run the Telegram bot; ≥ 30% proceed from free audit to preview, ≥ 5% purchase at least one Stars/credit pack, and measured average CPU cost stays ≤ 10% of gross revenue per render.

---

## Assumptions & Open Decisions (Defaults Chosen for First Pass)

- **Bot Framework**: `aiogram 3` + SQLite (`aiosqlite` or stdlib `sqlite3` for zero extra server ops until >1k DAU) — simplest single-VPS deploy.
- **Primary Fork README**: `README.md` becomes a crisp **EN / RU bilingual landing hub** (preserving upstream Chinese as `README.zh.md` linked at the top, and keeping `README.en.md` / `README.ru.md` detailed).
- **First-Pass Execution Scope**: Execute **Phase 0 (bilingual docs + Windows launchers + bug fixes)** and **Phase 1 (`realphone` core library + CLI + 6 presets + audit + video + tests)** first; scaffold **Phase 1b (`bot/`)** only as tested core service/handlers cleanly decoupled from live BotFather token (user supplies token + deploys VPS when ready).
- **Explicit Open Decisions for User (not blocking Phase 0/1)**:
  - `[NEEDS CLARIFICATION]`: Target primary market/currency for launch — RU/CIS (`Telegram Stars` + YooKassa/Crypto) vs Global EN (`Telegram Stars` + Stripe/LemonSqueezy)? *(Default: bilingual bot with Telegram Stars first, works globally with minimal onboarding!)*
  - `[NEEDS CLARIFICATION]`: Final brand/bot name & handle (working title: `RealPhone Lab` / `@realphone_lab_bot`).
  - `[NEEDS CLARIFICATION]`: Do you want to commit the `cafe.glb` GitHub Pages Web 3D viewer in Phase 2 as a marketing showcase for `homgorn/gary-hometown-3d-example`?
