import { normalizeLang, type Lang } from "./i18n";

export interface UserRow {
  user_id: number;
  lang: Lang;
  balance: number;
  username: string;
  created_at: number;
}

export async function ensureUser(
  db: D1Database,
  userId: number,
  defaultLang: string | undefined,
  username: string | undefined,
  signupBonus: number,
): Promise<UserRow> {
  const now = Math.floor(Date.now() / 1000);
  const lang = normalizeLang(defaultLang);
  const existing = await db.prepare("SELECT * FROM users WHERE user_id = ?").bind(userId).first<UserRow>();
  if (existing) return existing;

  const stmts: D1PreparedStatement[] = [
    db
      .prepare("INSERT OR IGNORE INTO users (user_id, lang, balance, username, created_at) VALUES (?, ?, ?, ?, ?)")
      .bind(userId, lang, signupBonus, username || "", now),
  ];
  if (signupBonus > 0) {
    stmts.push(
      db
        .prepare(
          "INSERT OR IGNORE INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, 'signup_bonus', ?, ?)",
        )
        .bind(`bonus:${userId}`, userId, signupBonus, `signup_bonus:${userId}`, now),
    );
  }
  await db.batch(stmts);
  const created = await db.prepare("SELECT * FROM users WHERE user_id = ?").bind(userId).first<UserRow>();
  if (!created) throw new Error("Failed to create user in D1");
  return created;
}

export async function setUserLang(db: D1Database, userId: number, lang: Lang): Promise<void> {
  await db.prepare("UPDATE users SET lang = ? WHERE user_id = ?").bind(lang, userId).run();
}

export async function grantStarsPayment(
  db: D1Database,
  userId: number,
  credits: number,
  chargeId: string,
  signupBonus: number,
): Promise<{ granted: boolean; balance: number }> {
  await ensureUser(db, userId, "en", "", signupBonus);
  const now = Math.floor(Date.now() / 1000);

  // Idempotent insert via UNIQUE(external_charge_id)
  const ins = await db
    .prepare(
      "INSERT OR IGNORE INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, 'stars_purchase', ?, ?)",
    )
    .bind(crypto.randomUUID(), userId, credits, chargeId, now)
    .run();

  const granted = (ins.meta?.changes ?? 0) > 0;
  if (granted) {
    await db.prepare("UPDATE users SET balance = balance + ? WHERE user_id = ?").bind(credits, userId).run();
  }
  const row = await db.prepare("SELECT balance FROM users WHERE user_id = ?").bind(userId).first<{ balance: number }>();
  return { granted, balance: row?.balance ?? 0 };
}

export async function chargeForJob(
  db: D1Database,
  userId: number,
  mode: string,
  presetId: string,
  cost: number,
): Promise<{ ok: boolean; jobId?: string; balance: number }> {
  const now = Math.floor(Date.now() / 1000);
  const jobId = crypto.randomUUID();
  if (cost > 0) {
    const upd = await db
      .prepare("UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?")
      .bind(cost, userId, cost)
      .run();
    if ((upd.meta?.changes ?? 0) === 0) {
      const row = await db.prepare("SELECT balance FROM users WHERE user_id = ?").bind(userId).first<{ balance: number }>();
      return { ok: false, balance: row?.balance ?? 0 };
    }
    await db.batch([
      db
        .prepare("INSERT INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, 'job_charge', NULL, ?)")
        .bind(crypto.randomUUID(), userId, -cost, now),
      db
        .prepare("INSERT INTO jobs (job_id, user_id, mode, preset_id, status, cost_credits, created_at) VALUES (?, ?, ?, ?, 'running', ?, ?)")
        .bind(jobId, userId, mode, presetId, cost, now),
    ]);
  } else {
    await db
      .prepare("INSERT INTO jobs (job_id, user_id, mode, preset_id, status, cost_credits, created_at) VALUES (?, ?, ?, ?, 'running', 0, ?)")
      .bind(jobId, userId, mode, presetId, now)
      .run();
  }
  const row = await db.prepare("SELECT balance FROM users WHERE user_id = ?").bind(userId).first<{ balance: number }>();
  return { ok: true, jobId, balance: row?.balance ?? 0 };
}

export async function failJobAndRefund(db: D1Database, jobId: string, errorCode: string): Promise<number> {
  const now = Math.floor(Date.now() / 1000);
  const job = await db
    .prepare("SELECT user_id, cost_credits, status FROM jobs WHERE job_id = ?")
    .bind(jobId)
    .first<{ user_id: number; cost_credits: number; status: string }>();
  if (!job || job.status === "failed") return 0;

  const upd = await db
    .prepare("UPDATE jobs SET status = 'failed', error_code = ? WHERE job_id = ? AND status != 'failed'")
    .bind(errorCode.slice(0, 80), jobId)
    .run();
  if ((upd.meta?.changes ?? 0) === 0 || job.cost_credits <= 0) return 0;

  await db.batch([
    db.prepare("UPDATE users SET balance = balance + ? WHERE user_id = ?").bind(job.cost_credits, job.user_id),
    db
      .prepare(
        "INSERT OR IGNORE INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, 'job_refund', ?, ?)",
      )
      .bind(crypto.randomUUID(), job.user_id, job.cost_credits, `refund:${jobId}`, now),
  ]);
  return job.cost_credits;
}

export async function finishJob(db: D1Database, jobId: string, durationMs: number): Promise<void> {
  await db
    .prepare("UPDATE jobs SET status = 'done', duration_ms = ? WHERE job_id = ?")
    .bind(durationMs, jobId)
    .run();
}
