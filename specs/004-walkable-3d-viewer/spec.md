# Feature Specification: Walkable 3D & 3DGS Browser Viewer (`004`)

**Feature Branch**: `004-walkable-3d-viewer`  
**Created**: 2026-12-27  
**Status**: Approved (Option A — site first, bot later)

## Goal
Ship a **free, zero-upload, interactive walkable 3D & 3D Gaussian Splatting viewer** on `realphone.r00m.ru` (`/en/showcase/3d-viewer/` & `/ru/showcase/3d-prosmotr/`) powered by **Three.js + `@sparkjsdev/spark` (World Labs Spark)**.

## Functional Requirements
- **Built-in Walkable Scene (0 KB external asset fetch):** Procedural Three.js Internet Café reconstructed from the exact centimeter coordinates in `video-to-scene/scene/cafe/blocks.py` (`7.0 × 12.2 × 2.75 m`, column, beam, 4 desk rows, 18 seats & monitors incl. CRT, counter, drink fridge) with **Day / Late-Night** lighting toggle.
- **Game-Like Navigation + Collision:** `WASD` / Arrow keys walk, Mouse Drag (or click PointerLock) look, `Q`/`E` elevation, `Shift` sprint, Reset Spawn, and **mobile touch controls** (On-screen move buttons + drag look). Bounding collision keeps player inside walls & above floor!
- **Universal Local Drag-and-Drop (Zero Server Upload):** Drop ANY local `.glb` / `.gltf` **or** 3DGS `.ply` / `.splat` / `.spz` / `.ksplat` / `.sog` (+ optional companion `*.lights.json` matching upstream `cafe.lights.json` format!) — bypasses Cloudflare Workers Static Assets 25 MiB per-file limit completely at `$0` compute.
- **SEO & Bundle Isolation:** Lazy-loaded **only** on the two viewer routes so all 38 main SEO pages keep their `4.45 KB` gzip JS budget and Lighthouse 100/100/100/100!
