"""Quantitative photo realism ruler derived from 52 real photos (`review/photo_stats.csv`).

Metrics ported from MIT-licensed `review/tools/stats.py` and `summary.py`:
Copyright (c) 2026 Gary (曹淦) — https://github.com/garycaogan/gary-hometown-3d
Envelope scoring & RU/EN recommendations Copyright (c) 2026 RealPhone Lab.
Licensed under the MIT License.

NOTE: `realism_score` is a technical distance metric against the 52-photo Jiangnan
smartphone reference ruler — NOT a forensic AI-content detector.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .io_utils import load_sdr_rgb

DATA_PATH = Path(__file__).resolve().parent / "data" / "photo_envelopes.json"

SCENE_LABELS = {
    "auto": ("Auto-detected", "Автоопределение"),
    "doorway_backlight": ("Dark interior facing bright doorway", "Тёмный интерьер против светлого проёма"),
    "indoor_hall": ("Indoor hall / dim room", "Интерьер / комната"),
    "indoor_kitchen": ("Kitchen / window side-light", "Кухня / боковой свет окна"),
    "outdoor_yard": ("Outdoor courtyard / street", "Улица / двор"),
    "ground_closeup": ("Ground / feet close-up", "Крупный план земли / поверхности"),
    "foliage_backlight": ("Backlit foliage / sky", "Листва / контровой свет"),
    "facade": ("Building facade", "Фасад здания"),
    "wood_door": ("Wood door / texture close-up", "Фактура дерева / двери"),
}

METRIC_ORDER = ("over", "d40", "p5", "p50", "p95", "S50", "S90", "C", "a", "b", "hf50", "edge", "empty")


def load_envelopes() -> dict[str, Any]:
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Missing photo envelopes snapshot: {DATA_PATH}")
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def compute_stats(img_u8: np.ndarray, max_edge: int = 960) -> dict[str, float]:
    """Compute quantitative brightness, color, sharpness, and clutter metrics on RGB uint8."""
    if img_u8.ndim != 3 or img_u8.shape[2] != 3:
        raise ValueError(f"Expected HxWx3 RGB array, got shape {img_u8.shape}")
    bgr = np.ascontiguousarray(img_u8[..., ::-1], dtype=np.uint8)
    h, w = bgr.shape[:2]
    scale = max_edge / float(max(h, w))
    if scale < 1.0:
        bgr = cv2.resize(bgr, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA)

    y_gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(bgr.astype(np.float32) / 255.0, cv2.COLOR_BGR2LAB)
    chroma = np.hypot(lab[..., 1], lab[..., 2])

    lap = cv2.Laplacian(y_gray, cv2.CV_32F)
    blk = 48
    bh, bw = y_gray.shape
    if bh >= blk and bw >= blk:
        blocks = [float(lap[yy : yy + blk, xx : xx + blk].std()) for yy in range(0, bh - blk + 1, blk) for xx in range(0, bw - blk + 1, blk)]
    else:
        blocks = [float(lap.std())]
    blocks_arr = np.asarray(blocks, dtype=np.float32)

    edges = cv2.Canny(cv2.GaussianBlur(y_gray.astype(np.uint8), (0, 0), 1.0), 25, 70) > 0
    if bh >= blk and bw >= blk:
        e_blocks = np.asarray(
            [float(edges[yy : yy + blk, xx : xx + blk].mean()) for yy in range(0, bh - blk + 1, blk) for xx in range(0, bw - blk + 1, blk)],
            dtype=np.float32,
        )
    else:
        e_blocks = np.asarray([float(edges.mean())], dtype=np.float32)

    mid_mask = (y_gray > 25.0) & (y_gray < 245.0)
    mx = bgr.max(axis=2)

    def _safe(val: float) -> float:
        return round(float(val), 2) if math.isfinite(float(val)) else 0.0

    return {
        "over": _safe((mx >= 250).mean() * 100.0),
        "hi": _safe((y_gray >= 235).mean() * 100.0),
        "d20": _safe((y_gray < 20).mean() * 100.0),
        "d40": _safe((y_gray < 40).mean() * 100.0),
        "p5": _safe(np.percentile(y_gray, 5)),
        "p50": _safe(np.median(y_gray)),
        "p95": _safe(np.percentile(y_gray, 95)),
        "S50": _safe(np.median(hsv[..., 1][mid_mask]) / 2.55 if mid_mask.any() else 0.0),
        "S90": _safe(np.percentile(hsv[..., 1][mid_mask], 90) / 2.55 if mid_mask.any() else 0.0),
        "C": _safe(chroma.mean()),
        "C95": _safe(np.percentile(chroma, 95)),
        "a": _safe(lab[..., 1][mid_mask].mean() if mid_mask.any() else 0.0),
        "b": _safe(lab[..., 2][mid_mask].mean() if mid_mask.any() else 0.0),
        "hf50": _safe(np.median(blocks_arr)),
        "hf90": _safe(np.percentile(blocks_arr, 90)),
        "flat": _safe((blocks_arr < 3.0).mean() * 100.0),
        "edge": _safe(edges.mean() * 100.0),
        "empty": _safe((e_blocks < 0.01).mean() * 100.0),
    }


def _pick_scene(metrics: dict[str, float], envelopes: dict[str, Any]) -> str:
    cats = envelopes["categories"]
    if metrics["d40"] >= 50.0 and metrics["p50"] < 45.0:
        return "doorway_backlight"
    if metrics["S50"] >= 35.0 and metrics["p50"] >= 70.0 and metrics["p50"] <= 125.0:
        return "foliage_backlight"
    best_id, best_dist = "outdoor_yard", float("inf")
    for cid, cdata in cats.items():
        env = cdata["metrics"]
        d = 0.0
        for key, weight in (("p50", 1.2), ("d40", 1.0), ("S50", 0.6)):
            med = env[key]["median"]
            span = max(env[key]["max"] - env[key]["min"], 12.0)
            d += weight * abs(metrics[key] - med) / span
        if d < best_dist:
            best_id, best_dist = cid, d
    return best_id


def _build_issues(metrics: dict[str, float], env: dict[str, dict[str, float]]) -> tuple[list[dict[str, Any]], float, str]:
    checks = [
        (
            "S50",
            "oversaturated",
            "Saturation looks overly vivid compared to real smartphone photos.",
            "Насыщенность заметно выше реальных снимков со смартфона — характерный признак AI/CGI.",
            "pixel8_walk",
            1.3,
        ),
        (
            "d40",
            "shadow_range",
            "Near-black shadow ratio falls outside natural phone exposure.",
            "Доля глубоких теней (<40) выходит за рамки естественной экспозиции смартфона.",
            "night_corridor",
            1.2,
        ),
        (
            "over",
            "clipped_highlights",
            "Highlight clipping differs strongly from real camera latitude.",
            "Доля пересветов (≥250) заметно отличается от реального динамического диапазона.",
            "iphone14_day",
            0.9,
        ),
        (
            "b",
            "color_cast_by",
            "Yellow/blue color cast (Lab b*) drifts outside typical phone balance.",
            "Жёлто-синий оттенок (Lab b*) выходит за привычный баланс смартфона.",
            "pixel8_walk",
            0.9,
        ),
        (
            "hf50",
            "texture_sharpness",
            "Mid-texture sharpness is unusually smooth or overly crisp for a phone.",
            "Резкость средних деталей нетипична (слишком мыльно или слишком «стерильно» для телефона).",
            "messenger_2x",
            1.0,
        ),
        (
            "p5",
            "black_floor",
            "Black floor (p5) looks either crushed to pure zero or overly washed out.",
            "Точка чёрного (p5) либо провалена в абсолютный ноль, либо слишком выбелена.",
            "night_corridor",
            1.1,
        ),
        (
            "edge",
            "edge_density",
            "Edge clutter density deviates from typical real-world scenes.",
            "Плотность контуров/фактуры отличается от реальных кадров того же типа.",
            "old_android",
            0.7,
        ),
    ]

    issues: list[dict[str, Any]] = []
    penalty = 0.0
    preset_votes: dict[str, float] = {}

    for metric_key, code, msg_en, msg_ru, hint_preset, weight in checks:
        val = metrics[metric_key]
        bounds = env[metric_key]
        lo, hi = float(bounds["min"]), float(bounds["max"])
        span = max(hi - lo, 8.0 if metric_key in ("p5", "p50", "hf50") else 5.0)
        if val < lo:
            dist = (lo - val) / span
            direction = "low"
        elif val > hi:
            dist = (val - hi) / span
            direction = "high"
        else:
            dist = 0.0
            direction = "ok"

        if dist > 0.05:
            sev = "high" if dist >= 0.75 else ("medium" if dist >= 0.3 else "low")
            penalty += min(28.0, dist * 16.0 * weight)
            preset_votes[hint_preset] = preset_votes.get(hint_preset, 0.0) + dist * weight
            issues.append(
                {
                    "code": code,
                    "severity": sev,
                    "direction": direction,
                    "metric": metric_key,
                    "actual": round(val, 2),
                    "target_range": [round(lo, 1), round(hi, 1)],
                    "message_en": msg_en,
                    "message_ru": msg_ru,
                }
            )

    # Extra penalty for completely flat zero-noise images (typical synthetic gradients / AI plastic)
    if metrics["flat"] > 80.0 and metrics["hf50"] < 2.5:
        penalty += 22.0
        preset_votes["messenger_2x"] = preset_votes.get("messenger_2x", 0.0) + 1.5
        issues.append(
            {
                "code": "plastic_flatness",
                "severity": "high",
                "direction": "high",
                "metric": "flat",
                "actual": round(metrics["flat"], 1),
                "target_range": [0.0, 45.0],
                "message_en": "Large areas are completely noiseless and flat — typical of synthetic renders.",
                "message_ru": "Большие зоны идеально гладкие и без шума — явный признак синтетики/CGI.",
            }
        )

    issues.sort(key=lambda x: {"high": 0, "medium": 1, "low": 2}[x["severity"]])
    score = max(0.0, min(100.0, 100.0 - penalty))
    if preset_votes:
        rec = max(preset_votes.items(), key=lambda kv: kv[1])[0]
    else:
        rec = "subtle_raw" if score >= 82.0 else "iphone14_day"
    return issues, round(score, 1), rec


def audit_image(img_u8: np.ndarray, scene: str = "auto", lang: str = "en") -> dict[str, Any]:
    """Audit an RGB uint8 image against the 52-photo Jiangnan reference envelopes."""
    envelopes = load_envelopes()
    metrics = compute_stats(img_u8)
    cats = envelopes["categories"]
    scene_id = _pick_scene(metrics, envelopes) if scene == "auto" or scene not in cats else scene
    env = cats[scene_id]["metrics"]
    issues, score, rec_preset = _build_issues(metrics, env)
    is_ru = lang.lower().startswith("ru")
    label_en, label_ru = SCENE_LABELS.get(scene_id, (scene_id, scene_id))
    return {
        "realism_score": score,
        "scene_profile": scene_id,
        "scene_label": label_ru if is_ru else label_en,
        "sample_count": cats[scene_id]["count"],
        "recommended_preset": rec_preset,
        "metrics": metrics,
        "issues": issues,
        "note": (
            "Техническое расстояние до эталонной линейки из 52 реальных фото (не криминалистический детектор)."
            if is_ru
            else "Technical distance against the 52-photo reference ruler (not a forensic AI detector)."
        ),
    }


def audit_file(path: Path | str, scene: str = "auto", lang: str = "en") -> dict[str, Any]:
    img = load_sdr_rgb(path, max_px=1920)
    res = audit_image(img, scene=scene, lang=lang)
    res["input"] = str(path)
    return res


def format_report(report: dict[str, Any], lang: str = "en") -> str:
    is_ru = lang.lower().startswith("ru")
    m = report["metrics"]
    lines = [
        f"RealPhone Realism Audit ({report['scene_label']}, n={report['sample_count']})",
        f"{'Индекс реализма' if is_ru else 'Realism score'}: {report['realism_score']:.1f}/100",
        f"{'Рекомендуемый пресет' if is_ru else 'Recommended preset'}: {report['recommended_preset']}",
        (
            f"p5={m['p5']:.0f} p50={m['p50']:.0f} p95={m['p95']:.0f} | "
            f"dark<40={m['d40']:.1f}% over>=250={m['over']:.1f}% | "
            f"S50={m['S50']:.1f}% S90={m['S90']:.1f}% | "
            f"Lab a*={m['a']:+.1f} b*={m['b']:+.1f} | hf50={m['hf50']:.1f} edge={m['edge']:.1f}%"
        ),
    ]
    if report["issues"]:
        lines.append("Проблемы:" if is_ru else "Issues:")
        for it in report["issues"][:5]:
            msg = it["message_ru"] if is_ru else it["message_en"]
            lo, hi = it["target_range"]
            lines.append(f"  - [{it['severity'].upper()}] {it['metric']}={it['actual']} (ref {lo}..{hi}): {msg}")
    else:
        lines.append(
            "Все ключевые метрики попадают в диапазон реальных фото."
            if is_ru
            else "All key metrics fall within real-photo reference bounds."
        )
    lines.append(report["note"])
    return "\n".join(lines)
