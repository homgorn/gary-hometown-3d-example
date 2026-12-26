"""SQLite user profile, idempotent Telegram Stars credit ledger, and job tracking."""
from __future__ import annotations

import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any


class InsufficientCreditsError(RuntimeError):
    def __init__(self, have: int, need: int):
        super().__init__(f"Insufficient credits: have {have}, need {need}")
        self.have = have
        self.need = need


class Ledger:
    """Thread-safe-enough single-process SQLite ledger with atomic credit transitions."""

    def __init__(self, db_path: Path | str, signup_bonus: int = 3):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.signup_bonus = int(signup_bonus)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    lang TEXT NOT NULL DEFAULT 'en',
                    balance INTEGER NOT NULL DEFAULT 0,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS ledger (
                    tx_id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(user_id),
                    delta INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    external_charge_id TEXT UNIQUE,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(user_id),
                    mode TEXT NOT NULL,
                    preset_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    cost_credits INTEGER NOT NULL,
                    duration_ms REAL,
                    error_code TEXT,
                    created_at REAL NOT NULL
                );
                """
            )

    def ensure_user(self, user_id: int, default_lang: str = "en") -> dict[str, Any]:
        lang = "ru" if default_lang.lower().startswith("ru") else "en"
        now = time.time()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO users (user_id, lang, balance, created_at) VALUES (?, ?, ?, ?)",
                    (user_id, lang, self.signup_bonus, now),
                )
                if self.signup_bonus > 0:
                    conn.execute(
                        "INSERT INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (uuid.uuid4().hex, user_id, self.signup_bonus, "signup_bonus", None, now),
                    )
                row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
            conn.commit()
            return dict(row)

    def set_lang(self, user_id: int, lang: str) -> None:
        self.ensure_user(user_id, default_lang=lang)
        norm = "ru" if lang.lower().startswith("ru") else "en"
        with self._connect() as conn:
            conn.execute("UPDATE users SET lang = ? WHERE user_id = ?", (norm, user_id))
            conn.commit()

    def get_balance(self, user_id: int) -> int:
        return int(self.ensure_user(user_id)["balance"])

    def grant_stars_payment(self, user_id: int, credits: int, charge_id: str) -> tuple[bool, int]:
        """Idempotently grant credits for a Telegram Stars charge ID.

        Returns `(granted_now, new_balance)`.
        """
        if credits <= 0:
            raise ValueError("Credits must be positive")
        if not charge_id:
            raise ValueError("charge_id is required for idempotency")
        self.ensure_user(user_id)
        now = time.time()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute(
                "SELECT tx_id FROM ledger WHERE external_charge_id = ?", (charge_id,)
            ).fetchone()
            if existing is not None:
                bal = conn.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)).fetchone()["balance"]
                conn.commit()
                return False, int(bal)
            conn.execute(
                "INSERT INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (uuid.uuid4().hex, user_id, int(credits), "stars_purchase", charge_id, now),
            )
            conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (int(credits), user_id))
            bal = conn.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)).fetchone()["balance"]
            conn.commit()
            return True, int(bal)

    def charge_for_job(self, user_id: int, mode: str, preset_id: str, cost: int) -> str:
        self.ensure_user(user_id)
        job_id = uuid.uuid4().hex
        now = time.time()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            bal = int(conn.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)).fetchone()["balance"])
            if cost > 0 and bal < cost:
                conn.rollback()
                raise InsufficientCreditsError(have=bal, need=cost)
            if cost > 0:
                conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (cost, user_id))
                conn.execute(
                    "INSERT INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (uuid.uuid4().hex, user_id, -cost, "job_charge", None, now),
                )
            conn.execute(
                "INSERT INTO jobs (job_id, user_id, mode, preset_id, status, cost_credits, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (job_id, user_id, mode, preset_id, "running", cost, now),
            )
            conn.commit()
        return job_id

    def finish_job(self, job_id: str, duration_ms: float) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE jobs SET status = 'done', duration_ms = ? WHERE job_id = ?",
                (float(duration_ms), job_id),
            )
            conn.commit()

    def fail_job_and_refund(self, job_id: str, error_code: str) -> int:
        """Mark job failed and atomically refund charged credits (if not already refunded)."""
        now = time.time()
        refunded = 0
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT user_id, cost_credits, status FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            if row is None or row["status"] == "failed":
                conn.rollback()
                return 0
            cost = int(row["cost_credits"])
            conn.execute(
                "UPDATE jobs SET status = 'failed', error_code = ? WHERE job_id = ?",
                (error_code[:80], job_id),
            )
            if cost > 0:
                conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (cost, row["user_id"]))
                conn.execute(
                    "INSERT INTO ledger (tx_id, user_id, delta, reason, external_charge_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (uuid.uuid4().hex, row["user_id"], cost, "job_refund", f"refund:{job_id}", now),
                )
                refunded = cost
            conn.commit()
        return refunded
