-- Migration 0003: Async RunPod GPU jobs (TRELLIS.2 img2glb + DA3/gsplat vid2tour) & published R2 assets
CREATE TABLE IF NOT EXISTS gen_jobs (
  job_id TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  kind TEXT NOT NULL,                  -- 'img2glb' | 'vid2tour'
  status TEXT NOT NULL,                -- 'queued' | 'running' | 'completed' | 'failed'
  provider TEXT NOT NULL DEFAULT 'runpod',
  external_job_id TEXT,
  input_url TEXT NOT NULL,
  options_json TEXT NOT NULL DEFAULT '{}',
  cost_credits INTEGER NOT NULL,
  asset_slug TEXT,
  error_code TEXT,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS published_assets (
  slug TEXT PRIMARY KEY,
  owner_user_id INTEGER,
  kind TEXT NOT NULL,                  -- 'glb' | 'tour_3dgs'
  title TEXT NOT NULL,
  splat_url TEXT,
  glb_url TEXT,
  thumb_url TEXT,
  size_bytes INTEGER DEFAULT 0,
  is_public INTEGER NOT NULL DEFAULT 0,
  views INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_gen_jobs_user ON gen_jobs(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_gen_jobs_ext ON gen_jobs(external_job_id);
CREATE INDEX IF NOT EXISTS idx_assets_public ON published_assets(is_public, created_at DESC);

-- Seed built-in public showcase demo so /tour/?demo=cafe and /api/assets/cafe-demo work immediately at $0
INSERT OR REPLACE INTO published_assets (slug, owner_user_id, kind, title, splat_url, glb_url, thumb_url, size_bytes, is_public, views, created_at) VALUES
  ('cafe-demo', NULL, 'glb', 'Jiangnan Internet Cafe (Built-in Demo)', NULL, NULL, 'https://realphone.r00m.ru/demos/cafe-original.jpg', 0, 1, 0, 1766820000);

INSERT OR REPLACE INTO roadmap_items (id, phase, option_code, status, title_en, title_ru, summary, updated_at) VALUES
  ('rm_opt_b_trellis', 'Phase 3', 'Б', 'in_progress', 'Photo -> 3D .glb MVP (TRELLIS.2 MIT)', 'Фото -> 3D .glb MVP (TRELLIS.2 MIT)', 'Control plane, D1 schema, RunPod worker Dockerfile, and EN/RU tool pages shipped; awaiting RUNPOD_API_KEY + R2 enable for live GPU.', '2026-12-27'),
  ('rm_opt_v_3dgs_tour', 'Phase 4', 'В', 'in_progress', 'Video -> Walkable 3DGS Room Tour', 'Видео комнаты -> 3DGS тур по ссылке', 'Shareable /tour/ Spark viewer, D1 assets API, DA3+gsplat RunPod worker Dockerfile, and EN/RU pages shipped; awaiting RUNPOD_API_KEY + R2 enable.', '2026-12-27');
