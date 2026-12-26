"""RealPhone Lab — CPU-first smartphone camera emulation & quantitative realism audit.

Derived from MIT-licensed `post/phone.py` and `review/tools/stats.py`:
Copyright (c) 2026 Gary (曹淦) — https://github.com/garycaogan/gary-hometown-3d
Additional SDR/video/audit/bilingual extensions Copyright (c) 2026 RealPhone Lab.
Licensed under the MIT License.
"""
from __future__ import annotations

__version__ = "0.1.0"

from .audit import audit_file, audit_image, compute_stats, format_report
from .pipeline import process_exr_file, process_photo_file, process_sdr_array
from .presets import get_preset, list_presets, load_presets

__all__ = [
    "__version__",
    "audit_file",
    "audit_image",
    "compute_stats",
    "format_report",
    "get_preset",
    "list_presets",
    "load_presets",
    "process_exr_file",
    "process_photo_file",
    "process_sdr_array",
]
