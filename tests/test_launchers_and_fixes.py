"""Tests for cross-platform launchers (bl.py, v2s.py) and upstream bug fixes."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_py(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def test_bl_launcher_help_and_blender_lookup():
    res = run_py("bl.py", "--help")
    assert res.returncode == 0, res.stderr
    assert "preview" in res.stdout and "shots" in res.stdout


def test_v2s_launcher_help():
    res = run_py("v2s.py", "--help")
    assert res.returncode == 0, res.stderr
    assert "match" in res.stdout and "export" in res.stdout


def test_review_stats_runs_on_windows_paths():
    sample = ROOT / "docs" / "images" / "v2s_side.jpg"
    res = run_py("review/tools/stats.py", str(sample))
    assert res.returncode == 0, res.stderr
    assert "v2s_side.jpg" in res.stdout


def test_review_summary_uses_pathlib_not_unix_rsplit():
    text = (ROOT / "review" / "tools" / "summary.py").read_text(encoding="utf-8")
    assert "rsplit('/review/'" not in text
    assert "Path(__file__).resolve().parents[2]" in text


def test_review_edge_ratio_uses_pathlib_not_unix_rsplit():
    text = (ROOT / "review" / "tools" / "edge_ratio.py").read_text(encoding="utf-8")
    assert "rsplit('/review/'" not in text
    assert "Path(__file__).resolve().parents[2]" in text


def test_post_readme_has_no_broken_notes_link():
    text = (ROOT / "post" / "README.md").read_text(encoding="utf-8")
    assert "review/NOTES.md" not in text
    assert "真照片尺子.md" in text


def test_match_camera_help_and_missing_image_error(tmp_path: Path):
    help_res = run_py("video-to-scene/tools/match_camera.py", "--help")
    assert help_res.returncode == 0, help_res.stderr
    assert "--draw" in help_res.stdout and "--drop" in help_res.stdout

    bad_json = tmp_path / "missing.json"
    bad_json.write_text(
        '{"image": "does/not/exist.jpg", "guess": {"p":[0,0,1],"look":[0,2,1],"fov":60}, "fixed": []}',
        encoding="utf-8",
    )
    res = run_py("video-to-scene/tools/match_camera.py", str(bad_json))
    assert res.returncode != 0
    assert "AttributeError" not in res.stderr
    assert "not found" in res.stderr.lower() or "missing" in res.stderr.lower() or "不存在" in res.stderr


def test_match_camera_draw_creates_labeled_image(tmp_path: Path):
    out_img = tmp_path / "match_out.jpg"
    res = run_py(
        "video-to-scene/tools/match_camera.py",
        "video-to-scene/examples/cafe_match.json",
        "--draw",
        str(out_img),
    )
    assert res.returncode == 0, res.stderr
    assert out_img.exists() and out_img.stat().st_size > 10_000
    assert "cafe" in res.stdout.lower() or "fov" in res.stdout.lower()
