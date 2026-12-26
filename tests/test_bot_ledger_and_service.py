"""Offline unit tests for Telegram bot ledger, Stars idempotency, refunds, and TTL cleanup."""
from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

from bot.config import BotConfig
from bot.ledger import InsufficientCreditsError, Ledger
from bot.service import RealPhoneBotService, sweep_expired_temp_dirs

SAMPLE = Path(__file__).resolve().parents[1] / "docs" / "images" / "v2s_side.jpg"


def test_signup_bonus_and_stars_idempotency(tmp_path: Path):
    ledger = Ledger(tmp_path / "test.sqlite3", signup_bonus=3)
    user = ledger.ensure_user(101, default_lang="ru")
    assert user["balance"] == 3 and user["lang"] == "ru"

    granted1, bal1 = ledger.grant_stars_payment(101, 25, "charge_abc")
    granted2, bal2 = ledger.grant_stars_payment(101, 25, "charge_abc")
    assert granted1 is True and bal1 == 28
    assert granted2 is False and bal2 == 28


def test_charge_insufficient_and_refund(tmp_path: Path):
    ledger = Ledger(tmp_path / "test.sqlite3", signup_bonus=1)
    job_id = ledger.charge_for_job(202, "photo_hd", "iphone14_day", 1)
    assert ledger.get_balance(202) == 0

    with pytest.raises(InsufficientCreditsError):
        ledger.charge_for_job(202, "photo_hd", "iphone14_day", 1)

    refunded = ledger.fail_job_and_refund(job_id, "RuntimeError")
    assert refunded == 1 and ledger.get_balance(202) == 1
    assert ledger.fail_job_and_refund(job_id, "RuntimeError") == 0
    assert ledger.get_balance(202) == 1


def test_service_free_audit_paid_hd_and_ttl_sweep(tmp_path: Path):
    cfg = BotConfig(
        db_path=tmp_path / "bot.sqlite3",
        temp_root=tmp_path / "tmp",
        temp_ttl_seconds=60,
        signup_bonus_credits=2,
        hd_photo_cost=1,
    )
    svc = RealPhoneBotService(cfg)

    preview = tmp_path / "prev.jpg"
    free_res = svc.run_free_audit_and_preview(303, SAMPLE, preview)
    assert preview.exists() and free_res["balance"] == 2
    assert "realism_score" in free_res["report"]

    hd_out = tmp_path / "hd.jpg"
    paid_res = svc.run_paid_hd_photo(303, SAMPLE, hd_out, "pixel8_walk")
    assert hd_out.exists() and paid_res["balance"] == 1

    # Failed job refunds credit automatically
    with pytest.raises(FileNotFoundError):
        svc.run_paid_hd_photo(303, tmp_path / "nope.jpg", tmp_path / "out2.jpg", "iphone14_day")
    assert svc.ledger.get_balance(303) == 1

    old_dir = cfg.temp_root / "job_old"
    old_dir.mkdir(parents=True)
    old_ts = time.time() - 120
    os.utime(old_dir, (old_ts, old_ts))
    assert sweep_expired_temp_dirs(cfg.temp_root, ttl_seconds=60) == 1
    assert not old_dir.exists()
