"""Preset loader & localized metadata for RealPhone Lab.

MIT License - Copyright (c) 2026 RealPhone Lab & Gary (曹淦).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PRESETS_DIR = Path(__file__).resolve().parent / "presets"
REQUIRED_KEYS = (
    "id",
    "name_en",
    "name_ru",
    "desc_en",
    "desc_ru",
    "scene_type",
    "default_iso",
    "default_shutter",
    "default_ev",
    "default_ls",
    "jpeg_quality",
    "recompress_passes",
    "recompress_quality",
    "phone",
)


def load_presets() -> dict[str, dict[str, Any]]:
    """Load and validate all JSON camera presets shipped in realphone/presets/."""
    presets: dict[str, dict[str, Any]] = {}
    for p in sorted(PRESETS_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError(f"Preset {p.name} missing required key: {key}")
        presets[data["id"]] = data
    if not presets:
        raise RuntimeError(f"No presets found in {PRESETS_DIR}")
    return presets


def get_preset(preset_id: str) -> dict[str, Any]:
    presets = load_presets()
    normalized = preset_id.replace("-", "_")
    if normalized not in presets:
        avail = ", ".join(sorted(presets))
        raise KeyError(f"Unknown preset '{preset_id}'. Available: {avail}")
    return presets[normalized]


def list_presets(lang: str = "en") -> list[dict[str, Any]]:
    is_ru = lang.lower().startswith("ru")
    out = []
    for pid, p in load_presets().items():
        out.append(
            {
                "id": pid,
                "name": p["name_ru"] if is_ru else p["name_en"],
                "description": p["desc_ru"] if is_ru else p["desc_en"],
                "scene_type": p["scene_type"],
                "default_iso": p["default_iso"],
                "recompress_passes": p["recompress_passes"],
            }
        )
    return out
