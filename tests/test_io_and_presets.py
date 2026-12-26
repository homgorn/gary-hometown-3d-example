"""Tests for realphone I/O, Windows Unicode paths, lazy OpenEXR, and preset registry."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from realphone.io_utils import (
    apply_watermark,
    clamp_and_make_even,
    load_sdr_rgb,
    make_compare_sheet,
    save_sdr_rgb,
)
from realphone.presets import get_preset, list_presets, load_presets


def test_openexr_not_required_for_sdr_import(monkeypatch):
    monkeypatch.setitem(sys.modules, "OpenEXR", None)
    import realphone
    assert realphone.__version__


def test_load_and_save_cyrillic_windows_path(tmp_path: Path, gradient_rgb: np.ndarray):
    folder = tmp_path / "тест_фото"
    src = folder / "входной_кадр.png"
    dst = folder / "выход_айфон.jpg"
    save_sdr_rgb(gradient_rgb, src)
    loaded = load_sdr_rgb(src)
    assert loaded.shape == gradient_rgb.shape and loaded.dtype == np.uint8

    save_sdr_rgb(loaded, dst, quality=88, recompress_passes=2, recompress_quality=72)
    reloaded = load_sdr_rgb(dst)
    assert reloaded.shape == gradient_rgb.shape


def test_load_handles_rgba_grayscale_and_exif_rotation(tmp_path: Path):
    rgba_path = tmp_path / "alpha.png"
    rgba = np.zeros((100, 120, 4), dtype=np.uint8)
    rgba[..., 0] = 200
    rgba[..., 3] = 128
    Image.fromarray(rgba, mode="RGBA").save(rgba_path)
    out_rgba = load_sdr_rgb(rgba_path)
    assert out_rgba.shape == (100, 120, 3)

    gray_path = tmp_path / "gray.png"
    Image.fromarray(np.full((90, 90), 128, dtype=np.uint8), mode="L").save(gray_path)
    out_gray = load_sdr_rgb(gray_path)
    assert out_gray.shape == (90, 90, 3)

    exif_path = tmp_path / "rot.jpg"
    im = Image.fromarray(np.zeros((80, 160, 3), dtype=np.uint8))
    exif = im.getexif()
    exif[274] = 6  # Rotate 90 CW -> 160x80 portrait
    im.save(exif_path, exif=exif.tobytes())
    out_rot = load_sdr_rgb(exif_path)
    assert out_rot.shape == (160, 80, 3)


def test_clamp_and_make_even():
    big = np.zeros((3000, 4000, 3), dtype=np.uint8)
    out = clamp_and_make_even(big, max_px=2560)
    assert max(out.shape[:2]) <= 2560
    assert out.shape[0] % 2 == 0 and out.shape[1] % 2 == 0

    odd = np.zeros((101, 103, 3), dtype=np.uint8)
    out_odd = clamp_and_make_even(odd, max_px=2560)
    assert out_odd.shape == (100, 102, 3)


def test_watermark_and_compare_sheet(gradient_rgb: np.ndarray):
    wm = apply_watermark(gradient_rgb, "RealPhone Lab")
    assert wm.shape == gradient_rgb.shape
    assert not np.array_equal(wm, gradient_rgb)

    sheet = make_compare_sheet(gradient_rgb, wm, "BEFORE", "AFTER")
    assert sheet.shape[0] == gradient_rgb.shape[0]
    assert sheet.shape[1] > gradient_rgb.shape[1] * 2


def test_presets_registry_and_localization():
    presets = load_presets()
    assert len(presets) == 6
    expected = {"iphone14_day", "pixel8_walk", "night_corridor", "messenger_2x", "old_android", "subtle_raw"}
    assert expected.issubset(presets.keys())
    assert len(list_presets("ru")) == 6
    assert get_preset("iphone14-day")["id"] == "iphone14_day"
    with pytest.raises(KeyError):
        get_preset("nonexistent_preset")
