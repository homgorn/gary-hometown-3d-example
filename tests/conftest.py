"""Shared synthetic fixtures for offline RealPhone Lab & fork tests."""
from __future__ import annotations

import numpy as np
import pytest


@pytest.fixture
def gradient_rgb() -> np.ndarray:
    """Smooth 320x240 RGB gradient simulating an overly clean synthetic render."""
    h, w = 240, 320
    x = np.linspace(0, 255, w, dtype=np.float32)
    y = np.linspace(0, 255, h, dtype=np.float32)
    gx, gy = np.meshgrid(x, y)
    rgb = np.stack([gx, gy * 0.8 + 20, 255 - gx * 0.5], axis=-1)
    return np.clip(rgb, 0, 255).astype(np.uint8)


@pytest.fixture
def dark_flat_rgb() -> np.ndarray:
    """Low-light corridor-like flat frame (value ~18)."""
    return np.full((240, 320, 3), 18, dtype=np.uint8)


@pytest.fixture
def oversaturated_rgb() -> np.ndarray:
    """Synthetic neon/AI-slop image: pure primary stripes, zero dark shadows."""
    img = np.zeros((240, 320, 3), dtype=np.uint8)
    img[:, :106] = (255, 40, 40)
    img[:, 106:212] = (40, 255, 40)
    img[:, 212:] = (60, 120, 255)
    return img


@pytest.fixture
def pure_black_rgb() -> np.ndarray:
    return np.zeros((128, 128, 3), dtype=np.uint8)


@pytest.fixture
def pure_white_rgb() -> np.ndarray:
    return np.full((128, 128, 3), 255, dtype=np.uint8)


@pytest.fixture
def tiny_rgb() -> np.ndarray:
    rng = np.random.default_rng(7)
    return rng.integers(0, 256, size=(32, 32, 3), dtype=np.uint8)
