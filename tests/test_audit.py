"""Tests for the quantitative Realism Audit ruler."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from realphone.audit import audit_file, audit_image, format_report

ROOT = Path(__file__).resolve().parents[1]


def test_edge_images_are_finite(pure_black_rgb, pure_white_rgb, tiny_rgb):
    for arr in (pure_black_rgb, pure_white_rgb, tiny_rgb):
        rep = audit_image(arr, scene="auto", lang="ru")
        assert 0.0 <= rep["realism_score"] <= 100.0
        for v in rep["metrics"].values():
            assert math.isfinite(v)
        assert isinstance(format_report(rep, "ru"), str)


def test_oversaturated_synthetic_scores_lower_than_realistic_sample(oversaturated_rgb):
    syn = audit_image(oversaturated_rgb, scene="outdoor_yard", lang="en")
    real_like = audit_file(ROOT / "docs" / "images" / "v2s_side.jpg", scene="indoor_hall", lang="en")
    assert syn["realism_score"] < real_like["realism_score"]
    assert len(syn["issues"]) >= 1


def test_ru_en_parity_keeps_numeric_scores(gradient_rgb):
    ru = audit_image(gradient_rgb, scene="indoor_hall", lang="ru")
    en = audit_image(gradient_rgb, scene="indoor_hall", lang="en")
    assert ru["realism_score"] == en["realism_score"]
    assert ru["metrics"] == en["metrics"]
    assert ru["scene_label"] != en["scene_label"]


def test_cli_audit_json():
    res = subprocess.run(
        [sys.executable, "-m", "realphone", "audit", str(ROOT / "docs" / "images" / "v2s_side.jpg"), "--lang", "ru", "--json"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=20,
    )
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert "realism_score" in data and "recommended_preset" in data
