"""Tests for the RealPhone camera ISP pipeline."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from realphone.pipeline import (
    linear_to_srgb,
    process_photo_file,
    process_sdr_array,
    srgb_to_linear,
)


def test_srgb_roundtrip():
    ramp = np.linspace(0.0, 1.0, 256, dtype=np.float32)
    back = linear_to_srgb(srgb_to_linear(ramp))
    assert np.allclose(ramp, back, atol=1e-4)


def test_deterministic_seed_and_strength_zero(gradient_rgb: np.ndarray):
    out1 = process_sdr_array(gradient_rgb, "iphone14_day", seed=123)
    out2 = process_sdr_array(gradient_rgb, "iphone14_day", seed=123)
    out3 = process_sdr_array(gradient_rgb, "iphone14_day", seed=999)
    assert out1.dtype == np.uint8 and out1.shape == gradient_rgb.shape
    assert np.array_equal(out1, out2)
    assert not np.array_equal(out1, out3)

    zero = process_sdr_array(gradient_rgb, "iphone14_day", seed=123, strength=0.0)
    assert np.array_equal(zero, gradient_rgb)


def test_night_corridor_lifts_black_floor_and_adds_noise(dark_flat_rgb: np.ndarray):
    out = process_sdr_array(dark_flat_rgb, "night_corridor", seed=42)
    assert out.std() > 0.5
    assert out.mean() > dark_flat_rgb.mean()


def test_ev_shift_is_monotonic(gradient_rgb: np.ndarray):
    darker = process_sdr_array(gradient_rgb, "iphone14_day", seed=7, ev=-1.0)
    brighter = process_sdr_array(gradient_rgb, "iphone14_day", seed=7, ev=1.0)
    assert brighter.mean() > darker.mean() + 15.0


def test_edge_images_no_crash(pure_black_rgb, pure_white_rgb, tiny_rgb):
    for arr in (pure_black_rgb, pure_white_rgb, tiny_rgb):
        out = process_sdr_array(arr, "old_android", seed=5)
        assert out.shape == arr.shape and out.dtype == np.uint8
    odd = np.full((217, 311, 3), 120, dtype=np.uint8)
    out_odd = process_sdr_array(odd, "messenger_2x", seed=5)
    assert out_odd.shape == odd.shape


def test_process_photo_file_with_compare_and_watermark(tmp_path: Path):
    sample = Path(__file__).resolve().parents[1] / "docs" / "images" / "v2s_side.jpg"
    out = tmp_path / "out.jpg"
    cmp = tmp_path / "cmp.jpg"
    meta = process_photo_file(sample, out, preset_id="messenger_2x", watermark=True, compare_path=cmp, max_px=1280)
    assert out.exists() and out.stat().st_size > 5_000
    assert cmp.exists() and cmp.stat().st_size > 10_000
    assert meta["preset"] == "messenger_2x" and meta["watermark"] is True
