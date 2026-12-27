# System Architecture — RealPhone Lab

| Layer | Directory | Host / Runtime | Cost Tier |
| --- | --- | --- | --- |
| SEO/GEO Site + Browser Studio + `/tma/` + `/tour/` + Walkable 3D Viewer | `web/` | Cloudflare Workers Static Assets (`realphone.r00m.ru`) | Free (`$0/mo`, 25 MiB/file cap) |
| Serverless Telegram Bot + Mini App + Gen3D Control Plane | `bot-worker/` | Cloudflare Workers Free (`realphone-bot.r00m.ru`, `grammY`) | Free (`$0/mo`, 64 MiB uncompressed limit) |
| GPU Serverless Workers (Options Б & В) | `gpu-workers/trellis2/`, `gpu-workers/video-3dgs/` | RunPod Serverless (A40/L40S/A100) + R2 | Pay-per-second (awaiting keys & R2) |
| Edge Relational DB | `bot-worker/migrations/` | Cloudflare D1 (`realphone-bot-db`, `EEUR`, `e8618250-3dd6-4694-9f81-56503cbc80ef`) | Free (`5M reads/day`, `100k writes/day`) |
| Core CPU Python Engine | `realphone/` | Local CLI / FastAPI Docker (`api/server.py`, `Dockerfile`) | Self-host VPS or Containers |
| Legacy Reference Bot (Python) | `bot/` | `aiogram 3` + SQLite | Reference only (superseded by `bot-worker/`) |
| Upstream 3D Scenes & Tools | `scene/`, `video-to-scene/`, `post/`, `review/` | Blender 5.2+ (`bl.py`, `v2s.py`) | Local / Cloud T4 GPU |

## Data Tables in D1 (`realphone-bot-db`)
- `users` — Telegram user profiles, locale (`en`/`ru`), credit balance
- `ledger` — Immutable credit log with `UNIQUE(external_charge_id)` for idempotent Stars (`XTR`) billing
- `jobs` — Processing status, preset, latency, refund tracking
- `roadmap_items` — Synced product roadmap (Options А / Б / В / Г + Phase 2–5)
- `research_docs` — Indexed deep-research findings & tool matrix
- `viewer_scenes` — Built-in & external scene catalog (coordinates, format, limits, license)
