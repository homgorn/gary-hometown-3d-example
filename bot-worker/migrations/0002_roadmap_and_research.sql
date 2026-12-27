-- Migration 0002: Product Roadmap, Research Notes & 3D Viewer Scene Registry
CREATE TABLE IF NOT EXISTS roadmap_items (
  id TEXT PRIMARY KEY,
  phase TEXT NOT NULL,
  option_code TEXT,
  status TEXT NOT NULL,
  title_en TEXT NOT NULL,
  title_ru TEXT NOT NULL,
  summary TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS research_docs (
  id TEXT PRIMARY KEY,
  topic TEXT NOT NULL,
  status TEXT NOT NULL,
  source_path TEXT NOT NULL,
  summary TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS viewer_scenes (
  id TEXT PRIMARY KEY,
  name_en TEXT NOT NULL,
  name_ru TEXT NOT NULL,
  format TEXT NOT NULL,
  source_url TEXT NOT NULL,
  license TEXT NOT NULL,
  is_builtin INTEGER NOT NULL DEFAULT 0,
  notes TEXT NOT NULL
);

INSERT OR REPLACE INTO roadmap_items (id, phase, option_code, status, title_en, title_ru, summary, updated_at) VALUES
  ('rm_realphone_mvp', 'Phase 1', 'MVP', 'done', 'RealPhone CPU ISP + 52-photo Audit', 'CPU-движок RealPhone + аудит 52 фото', '6 presets, SDR photo/video CLI, 28 pytest passed.', '2026-12-27'),
  ('rm_cf_web', 'Phase 1', 'WEB', 'done', 'Cloudflare EN/RU Site + SEO/GEO', 'Сайт на Cloudflare EN/RU + SEO/GEO', 'Astro 5 Workers Static Assets, Lighthouse 100/100/100/100, llms.txt.', '2026-12-27'),
  ('rm_tg_serverless', 'Phase 1', 'TG', 'done', 'Serverless grammY + D1 + /tma/', 'Серверлесс TG-бот + D1 + /tma/', '39.67 KiB Worker, Stars XTR ledger, HMAC initData auth, Dockerfile API.', '2026-12-27'),
  ('rm_opt_a_viewer', 'Phase 1.5', 'A', 'done', 'Walkable 3D & 3DGS Browser Viewer', 'Интерактивный 3D/3DGS вьюер с ходьбой', 'Three.js + Spark 2.0, WASD room from blocks.py, drag-drop GLB/PLY/SPZ/SPLAT.', '2026-12-27'),
  ('rm_opt_g_bot_live', 'Phase 2', 'Г', 'planned', 'Activate live @BotFather token & indexing', 'Активация токена бота и индексация', 'Set BOT_TOKEN/BOT_SECRET_TOKEN, GSC, Yandex Webmaster, IndexNow, Web Analytics.', '2026-12-27'),
  ('rm_opt_b_trellis', 'Phase 3', 'Б', 'planned', 'Photo -> 3D .glb MVP (TRELLIS.2 MIT)', 'Фото -> 3D .glb MVP (TRELLIS.2 MIT)', 'Serverless GPU ~$0.05-0.20/SKU, R2 storage, sell $1-5/SKU.', '2026-12-27'),
  ('rm_opt_v_3dgs_tour', 'Phase 4', 'В', 'planned', 'Video -> Walkable 3DGS Room Tour', 'Видео комнаты -> 3DGS тур по ссылке', 'VGGT/DA3 + gsplat + collision proxy + R2 + Spark/PlayCanvas viewer ($19-79/listing).', '2026-12-27'),
  ('rm_r2_cafe_glb', 'Phase 5', 'EXT', 'planned', 'Compress cafe.glb (<15 MB) onto Cloudflare R2', 'Сжатый cafe.glb (<15 МБ) в Cloudflare R2', 'Bypasses 25 MiB Workers Static Assets per-file limit for 1-click full mesh demo.', '2026-12-27');

INSERT OR REPLACE INTO research_docs (id, topic, status, source_path, summary, updated_at) VALUES
  ('res_upstream_audit', 'Upstream repo audit & Windows fixes', 'saved', 'CODE_REVIEW.md', 'MIT code vs CC BY 4.0 docs/assets, Windows rsplit/Unicode fixes, match_camera argparse, bl.py/v2s.py.', '2026-12-27'),
  ('res_realphone_mvp', 'Monetization & unit economics (CPU vs GPU)', 'saved', 'specs/001-realphone-mvp/research.md', 'CPU ISP margins 85-95% ($0.001-0.02/job) vs Cycles T4 GPU ($11-34/clip).', '2026-12-27'),
  ('res_walkable_3d_2026', 'Photo/Video -> Walkable 3D & 3DGS (Dec 2026)', 'saved', 'docs/research/2026-12-walkable-3d-and-3dgs.md', 'Spark 2.0, SuperSplat, PlayCanvas, Blender 5.3 native 3DGS, RealityScan 2.0, HunyuanWorld 2.0, TRELLIS.2 MIT, Marble EOL Jan 8 2027.', '2026-12-27');

INSERT OR REPLACE INTO viewer_scenes (id, name_en, name_ru, format, source_url, license, is_builtin, notes) VALUES
  ('cafe_blockout_live', 'Jiangnan Internet Cafe (Walkable Blockout)', 'Интернет-кафе Цзяннань (ходьба WASD)', 'Three.js procedural', 'video-to-scene/scene/cafe/blocks.py', 'MIT / CC BY 4.0', 1, 'Built directly from exact blocks.py coordinates (7.0x12.2x2.75m), day/late-night lighting toggle, floor & wall collision.'),
  ('cafe_full_glb', 'Jiangnan Internet Cafe (Full Textured GLB)', 'Интернет-кафе Цзяннань (полный GLB)', 'GLB + lights.json (60 MB)', 'https://github.com/garycaogan/gary-hometown-3d/releases/tag/v1.1', 'CC BY 4.0', 0, 'Exceeds 25 MiB Workers Static Assets cap; download from upstream v1.1 Release and drag-drop into viewer locally (optional R2 mirror in Phase 5).');
