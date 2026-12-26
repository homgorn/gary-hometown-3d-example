"""Job orchestration service for Telegram bot (zero Telegram network dependency)."""
from __future__ import annotations

import shutil
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from realphone.audit import audit_file, format_report
from realphone.pipeline import process_photo_file
from realphone.video import process_video_file

from .config import BotConfig
from .ledger import Ledger


def sweep_expired_temp_dirs(temp_root: Path, ttl_seconds: int, now: float | None = None) -> int:
    """Remove expired job temp folders older than ttl_seconds."""
    if not temp_root.is_dir():
        return 0
    ts = time.time() if now is None else now
    removed = 0
    for child in temp_root.iterdir():
        if not child.is_dir():
            continue
        age = ts - child.stat().st_mtime
        if age >= ttl_seconds:
            shutil.rmtree(child, ignore_errors=True)
            removed += 1
    return removed


class RealPhoneBotService:
    def __init__(self, config: BotConfig, ledger: Ledger | None = None):
        self.config = config
        self.ledger = ledger or Ledger(config.db_path, signup_bonus=config.signup_bonus_credits)
        self.config.temp_root.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def job_dir(self):
        d = self.config.temp_root / f"job_{uuid.uuid4().hex}"
        d.mkdir(parents=True, exist_ok=True)
        try:
            yield d
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def run_free_audit_and_preview(self, user_id: int, src_path: Path, out_preview: Path, preset_id: str | None = None) -> dict[str, Any]:
        user = self.ledger.ensure_user(user_id)
        lang = user["lang"]
        report = audit_file(src_path, scene="auto", lang=lang)
        chosen = preset_id or report["recommended_preset"]
        meta = process_photo_file(
            src_path,
            out_preview,
            preset_id=chosen,
            max_px=1280,
            watermark=True,
            quality=84,
        )
        return {
            "report": report,
            "report_text": format_report(report, lang=lang),
            "preview_meta": meta,
            "preset_used": chosen,
            "balance": user["balance"],
        }

    def run_paid_hd_photo(self, user_id: int, src_path: Path, out_path: Path, preset_id: str, strength: float = 1.0) -> dict[str, Any]:
        job_id = self.ledger.charge_for_job(user_id, "photo_hd", preset_id, self.config.hd_photo_cost)
        try:
            meta = process_photo_file(src_path, out_path, preset_id=preset_id, strength=strength, max_px=2560, watermark=False)
            self.ledger.finish_job(job_id, meta["elapsed_ms"])
            return {"job_id": job_id, "meta": meta, "balance": self.ledger.get_balance(user_id)}
        except Exception as exc:
            self.ledger.fail_job_and_refund(job_id, type(exc).__name__)
            raise

    def run_paid_video(self, user_id: int, src_path: Path, out_path: Path, preset_id: str = "pixel8_walk") -> dict[str, Any]:
        job_id = self.ledger.charge_for_job(user_id, "video_hd", preset_id, self.config.video_cost)
        try:
            meta = process_video_file(src_path, out_path, preset_id=preset_id, max_sec=self.config.max_video_sec, max_edge=1080)
            self.ledger.finish_job(job_id, meta["elapsed_ms"])
            return {"job_id": job_id, "meta": meta, "balance": self.ledger.get_balance(user_id)}
        except Exception as exc:
            self.ledger.fail_job_and_refund(job_id, type(exc).__name__)
            raise
