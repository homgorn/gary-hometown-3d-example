# RealPhone Lab & Bilingual Hometown-3D Fork Constitution

**Project**: `homgorn/gary-hometown-3d-example` (downstream commercial product & bilingual Windows-ready fork of `garycaogan/gary-hometown-3d`)

## Core Principles

### I. Library-First Architecture
Every reusable capability MUST live in a standalone, importable Python package (`realphone/`) with zero dependency on Telegram, HTTP frameworks, or Blender. Adapters (`bot/`, `api/`, CLI entrypoints, and repo launchers) stay thin and call the library interface directly.

### II. CLI & Structured I/O Contract
Every library operation MUST expose a CLI subcommand (`python -m realphone <cmd>`) accepting explicit paths/flags, emitting machine-readable JSON (`--json` or output `.json` file) plus concise human-readable summaries on stdout, and writing errors to stderr with non-zero exit codes.

### III. Test-First (TDD)
All new code in `realphone/`, cross-platform launchers, and bug fixes MUST follow Red-Green-Refactor using `pytest`: write a failing deterministic test first (synthetic NumPy images, golden metric assertions, edge-case inputs), verify failure, implement the minimal fix, and verify pass.

### IV. Cross-Platform & Upstream Hygiene
All new scripts and launchers MUST run identically on Windows 10/11 (PowerShell 5.1+), macOS, and Linux using Python `pathlib` (never hardcoded `/` splits, `/tmp`, `nice`, or Bash-only utilities). Upstream files under `scene/`, `post/phone.py`, `audio/`, and `cloud/` MUST remain backwards-compatible; bug fixes stay minimal and surgical.

### V. Licensing & Attribution Compliance (NON-NEGOTIABLE)
- Code derived from upstream `.py`/`.sh`/launcher files is **MIT** (`LICENSE`): commercial SaaS/bot use is permitted, preserving the original copyright notice (`Copyright (c) 2026 Gary (曹淦)`).
- Docs, scene files, textures, and images derived from upstream are **CC BY 4.0** (`LICENSE-场景和文档.md`): all forks/derivatives MUST retain attribution (`«江南老家，Gary 曹淦»` / `«照着 AI 视频建三维，Gary 曹淦»`) and a link to `https://github.com/garycaogan/gary-hometown-3d`.
- No third-party copyrighted photos, brand logos, or unlicensed audio may be committed to git.
- Positioning MUST focus on creative realism post-processing for 3D renders, VFX, UGC marketing, and photography — never marketing or enabling fraud, KYC/ID bypass, or deceptive impersonation.

### VI. CPU-First Unit Economics & User Privacy
Phase 1 monetizable capabilities MUST run profitably on cheap CPU workers (no mandatory GPU spend per user request). Heavy GPU pipelines (`scene/` Cycles rendering, `video-to-scene/boom/` Warp smoke) stay optional Phase 2+ modules. User-uploaded photos and videos MUST be processed in ephemeral temp directories, deleted automatically after delivery (configurable TTL, default ≤ 10 min), and never stored in git or logged as raw media.

### VII. Bilingual Product & Documentation (RU + EN)
User-facing docs, CLI help summaries, Realism Audit reports, preset descriptions, and Telegram bot UI copy MUST support both **Russian (`ru`)** and **English (`en`)** via structured locale files. Upstream Chinese documents remain accessible (linked, never erased) for reference and attribution.

### VIII. Honest Metrics & Verification Before Completion
No benchmark, pricing margin, test pass, or platform support claim may be shipped without direct local verification. Heavy assets (`*.blend`, `*.glb`, `*.zip`, `*.mp4` outputs) stay out of git commits (GitHub Releases or external object storage only).

## Technical Constraints

- **Python Floor**: Python 3.10+ (tested locally on Python 3.12, Windows 11).
- **Core Runtime Dependencies**: `numpy>=1.24`, `scipy>=1.12`, `opencv-python-headless>=4.8`, `Pillow>=10`, `ffmpeg` (optional for video/encode). `OpenEXR>=3.3` MUST be lazily imported so SDR photo/video workflows work without installing native OpenEXR bindings.
- **File Encoding**: UTF-8 without BOM for all code, JSON, and Markdown files.
- **Local Hardware Baseline**: NVIDIA GeForce GTX 850M (4 GB VRAM) — local verification targets CPU imaging, SDR/low-res Blender 5.2 tests, and headless unit tests; full Cycles 1080p production renders run only on cloud GPUs.

## Development Workflow & Quality Gates

1. Every major feature starts in `specs/<NNN-feature>/` with `spec.md`, `plan.md`, `tasks.md`.
2. Each completed task passes `pytest` plus a real smoke test on actual fixture media (synthetic + sample repo image) before commit.
3. No `git add -A`; stage explicit paths only. Verify `git status --short` before committing and pushing to `origin` (`homgorn/gary-hometown-3d-example`).
4. Before claiming any milestone done: re-run tests, verify CLI exit codes, inspect generated before/after images visually, and check links/attributions in RU/EN docs.

## Governance

This Constitution supersedes ad-hoc scripts and shortcuts. Amendments require updating this file, bumping the version, recording the date, and noting why the change is needed in the PR/commit message.

**Version**: 1.0.0 | **Ratified**: 2026-12-27 | **Last Amended**: 2026-12-27
