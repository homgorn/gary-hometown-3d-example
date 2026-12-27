# Deep Research (December 2026): Photo/Video → Photorealistic Walkable 3D Worlds & Objects

**Date:** 2026-12-27  
**Goal:** Turn photos or videos into photorealistic 3D scenes/objects (Blender or engines) and **walk inside them like a game**, with realistic SaaS / Telegram monetization economics on top of Cloudflare Free (`realphone.r00m.ru`).

---

## 1. Key Technical Insight: Why Walkable Photorealism Uses a Hybrid Stack

Photorealistic reconstructions from real video today rely primarily on **3D Gaussian Splatting (3DGS)** (millions of view-dependent colored ellipsoids) rather than hand-modeled triangles. Because splats have no solid surface physics, game-like walking uses **two layers**:

1. **Visual Layer:** 3DGS (`.spz` / `.sog` / `.rad` / `.ply`) — real-time photorealism in browser or engine.
2. **Collision / Physics Layer (invisible):** Simplified low-poly proxy mesh / bounding walls / NavMesh driving `WASD`, gravity, wall-sliding, and raycasts.

---

## 2. Verified 2026 Ecosystem Matrix

### A. Real Video/Photos of Existing Spaces → Walkable 3D Tour
| Tool | Role | Notes & License |
| --- | --- | --- |
| **Jawset Postshot** | Desktop local 3DGS training | Top reconstruction fidelity; requires NVIDIA GPU; freemium/commercial |
| **Brush** | Open-source local 3DGS trainer | Developer/artist flexible; requires capable NVIDIA GPU |
| **KIRI Engine** | Mobile + cloud 3DGS capture | Zero local GPU required; easy phone capture workflow |
| **gsplat** | Core CUDA/PyTorch 3DGS library | Best foundation for custom cloud GPU SaaS backends |
| **RealityScan 2.0** (Epic Games) | Classic photogrammetry → Mesh + PBR | Rebranded from RealityCapture; AI masking, aerial LiDAR, CLI |
| **SuperSplat** (PlayCanvas) | Free browser editor/cleaner | Clean floaters, crop, quantize, shrink `.ply` → `.sog` / `.spz` |
| **PlayCanvas** | Web-scale real-time 3DGS engine | Native `GSplat` component for browser walkthroughs |
| **Three.js + Spark 2.0** (`@sparkjsdev/spark`) | Open-source 3DGS inside Three.js | By World Labs; WebGL2, `SplatMesh`, `.ply`/`.spz`/`.splat`/`.ksplat`/`.sog`, streaming LOD (`.rad`), coexists with normal meshes |
| **Blender 5.3** | **Native 3DGS import & render** | Supports `.ply` & `.spz` natively in EEVEE & Cycles (incl. reflection rays & Geometry Nodes filtering). *(Local workstation currently runs Blender 5.2.)* |
| **Unreal Engine 5** | Heavy desktop/VP | Experimental native Gaussian Splat support + XGRIDS plugins + Nanite/NavMesh collision proxy |

### B. Single Photo / Short AI Video → Generated Explorable 3D World
- **Tencent HunyuanWorld / HY-World 2.0 + WorldMirror** (open-weight, ICML 2026 framework): generates explorable 3D spaces, dense point clouds, surface normals, and 3D Gaussians from text, images, or video.
- **World Labs Marble → Atlas** — **⚠️ CRITICAL DEADLINE:** Marble & Marble API are **discontinuing January 8, 2027** (downloads available until February 28, 2027) as World Labs transitions to **Atlas** (`posedImages2Splats`, `splats2Mesh`).

### C. Single Photo → Photorealistic 3D Object (Mesh + PBR `.glb`)
| Model | Type | PBR Quality | Commercial License |
| --- | --- | --- | --- |
| **Microsoft TRELLIS / TRELLIS.2** | Open weights | High (color, metallic, roughness, normal/alpha via SLAT) | **MIT License** — safest for commercial SaaS |
| **Tencent Hunyuan3D v2.1+** | Open weights | Studio-grade (sharp 4K/8K projections) | Community license — verify regional/enterprise terms |
| **Meshy / Tripo3D** | Commercial SaaS | High + built-in auto-rig/remesh | Proprietary paid plans required for full commercial use |

### D. Fast Feed-Forward Camera & Depth Recovery (Replacing Slow COLMAP)
- **VGGT** (Meta/Oxford), **Depth Anything 3 (DA3)**, and **MASt3R-SLAM** estimate uncalibrated video camera poses + dense depth/point clouds in a single forward pass.

### E. Pure Procedural Editable 3D (This Repo: `gary-hometown-3d/video-to-scene/`)
- Fully editable geometry, shared meshes, clean day/night lighting, MIT code + CC BY 4.0 assets — ideal for interactive films/scenes, but requires hours of iterative agent building rather than one-click capture.

---

## 3. Hardware & Cost Reality

- **Local machine (`NVIDIA GeForce GTX 850M`, 4 GB VRAM):** Cannot train 3DGS (`Postshot`/`Brush`/`gsplat`) or run `TRELLIS.2`/`HunyuanWorld`. **Can** comfortably render and walk inside optimized `.glb`/`.spz` worlds in the browser (**Three.js + Spark 2.0**) and inspect scenes in Blender.
- **Cloud GPU unit economics:**
  - `TRELLIS.2` (1 photo → `.glb`): **~$0.05–$0.20/asset** on serverless GPU → sell at **$1–$5/SKU**.
  - Room video → `VGGT/DA3 + gsplat` tour: **~$0.20–$1.50/tour** → sell at **$19–$79/listing**.
  - Cloudflare Workers Static Assets limit: **25 MiB per file** (larger `.glb`/`.spz` assets belong in **Cloudflare R2** or local drag-and-drop).

---

## 4. Product Decision (Dec 2026)

1. **NOW (Option A):** Ship free zero-upload **Walkable 3D & 3DGS Viewer** on `realphone.r00m.ru` (`/en/showcase/3d-viewer/` & `/ru/showcase/3d-prosmotr/`) using **Three.js + `@sparkjsdev/spark`** + built-in exact-coordinate Internet Café walkthrough (`video-to-scene/scene/cafe/blocks.py`) + drag-and-drop for `.glb`/`.gltf`/`.ply`/`.splat`/`.spz`/`.ksplat`/`.sog` + `lights.json` parser.
2. **NEXT (Roadmap):** Keep Options B (`TRELLIS.2` MIT photo→`.glb`), C (video→3DGS tour + R2), and D (live `@BotFather` token activation) cleanly sequenced in [`ROADMAP.md`](../../ROADMAP.md).
