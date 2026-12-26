"""Windows-safe SDR & lazy EXR I/O utilities for RealPhone Lab.

MIT License - Copyright (c) 2026 RealPhone Lab & Gary (曹淦).
"""
from __future__ import annotations

import io
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


def clamp_and_make_even(img: np.ndarray, max_px: int = 2560, min_px: int = 64) -> np.ndarray:
    """Clamp image long edge to max_px, ensure minimum dimensions and even H/W."""
    if img.ndim != 3 or img.shape[2] != 3:
        raise ValueError(f"Expected HxWx3 RGB array, got shape {img.shape}")
    h, w = img.shape[:2]
    long_edge = max(h, w)
    if max_px and long_edge > max_px:
        scale = max_px / float(long_edge)
        w = max(min_px, int(round(w * scale)))
        h = max(min_px, int(round(h * scale)))
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]
    if h < min_px or w < min_px:
        scale = max(min_px / max(h, 1), min_px / max(w, 1))
        w = max(min_px, int(round(w * scale)))
        h = max(min_px, int(round(h * scale)))
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_CUBIC)
    even_h = max(2, img.shape[0] - (img.shape[0] % 2))
    even_w = max(2, img.shape[1] - (img.shape[1] % 2))
    if even_h != img.shape[0] or even_w != img.shape[1]:
        img = img[:even_h, :even_w]
    return np.ascontiguousarray(img, dtype=np.uint8)


def load_sdr_rgb(path: Path | str, max_px: int = 2560) -> np.ndarray:
    """Load JPG/PNG/WebP/BMP as RGB uint8 with EXIF orientation & Unicode path safety."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Image file not found: {p}")
    if p.stat().st_size == 0:
        raise ValueError(f"Image file is empty: {p}")
    raw = p.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode != "RGB":
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                rgba = im.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[3])
                im = bg
            else:
                im = im.convert("RGB")
        arr = np.asarray(im, dtype=np.uint8)
    return clamp_and_make_even(arr, max_px=max_px) if max_px else np.ascontiguousarray(arr, dtype=np.uint8)


def save_sdr_rgb(
    img_u8: np.ndarray,
    path: Path | str,
    quality: int = 92,
    recompress_passes: int = 1,
    recompress_quality: int = 74,
) -> None:
    """Save RGB uint8 to JPG/PNG/WebP with Unicode path safety and optional messenger re-encode."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    ext = p.suffix.lower() or ".jpg"
    data = np.ascontiguousarray(img_u8, dtype=np.uint8)

    if recompress_passes > 1:
        for i in range(recompress_passes - 1):
            q = max(40, int(recompress_quality if i > 0 else min(quality, 86)))
            buf = io.BytesIO()
            Image.fromarray(data).save(buf, format="JPEG", quality=q, subsampling=2, optimize=False)
            buf.seek(0)
            with Image.open(buf) as reopened:
                data = np.asarray(reopened.convert("RGB"), dtype=np.uint8)

    im = Image.fromarray(data)
    out = io.BytesIO()
    if ext in (".jpg", ".jpeg"):
        im.save(out, format="JPEG", quality=int(quality), subsampling=2, optimize=False)
    elif ext == ".png":
        im.save(out, format="PNG", compress_level=3)
    elif ext == ".webp":
        im.save(out, format="WEBP", quality=int(quality), method=4)
    else:
        im.save(out, format="JPEG", quality=int(quality), subsampling=2)
    p.write_bytes(out.getvalue())


def read_exr_lazy(path: Path | str) -> np.ndarray:
    """Read linear Rec.709 EXR as float32 HxWx3; OpenEXR is imported only when needed."""
    try:
        import OpenEXR  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "OpenEXR is required only for .exr files. Install with `pip install OpenEXR>=3.3`."
        ) from exc

    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"EXR file not found: {p}")
    with OpenEXR.File(str(p)) as f:
        ch = f.channels()
        key = next((k for k in ("RGB", "RGBA") if k in ch), None) or next(
            (k for k in ch if k.endswith((".RGB", ".RGBA", "Combined"))), None
        )
        if key:
            arr = np.asarray(ch[key].pixels)
        else:
            mapped = {q.split(".")[-1]: q for q in ch}
            arr = np.stack([np.asarray(ch[mapped[c]].pixels) for c in "RGB"], axis=-1)
        arr = np.ascontiguousarray(arr[..., :3], dtype=np.float32)
    if not np.isfinite(float(arr.sum())):
        arr = np.nan_to_num(arr, nan=0.0, posinf=65504.0, neginf=0.0)
    return np.maximum(arr, 0.0, out=arr)


def _load_font(size: int) -> ImageFont.ImageFont:
    for candidate in ("DejaVuSans.ttf", "arial.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def apply_watermark(img_u8: np.ndarray, text: str = "RealPhone Lab preview") -> np.ndarray:
    """Apply subtle translucent corner badge watermark for free previews."""
    h, w = img_u8.shape[:2]
    base = Image.fromarray(img_u8).convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font_size = max(12, min(32, w // 36))
    font = _load_font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = max(6, font_size // 2)
    x0 = max(8, w - tw - pad * 3)
    y0 = max(8, h - th - pad * 3)
    draw.rounded_rectangle(
        (x0, y0, min(w - 6, x0 + tw + pad * 2), min(h - 6, y0 + th + pad * 2)),
        radius=6,
        fill=(18, 20, 23, 150),
    )
    draw.text((x0 + pad, y0 + pad - bbox[1]), text, font=font, fill=(247, 246, 242, 225))
    merged = Image.alpha_composite(base, overlay).convert("RGB")
    return np.asarray(merged, dtype=np.uint8)


def make_compare_sheet(
    before_u8: np.ndarray,
    after_u8: np.ndarray,
    label_left: str = "BEFORE",
    label_right: str = "AFTER",
) -> np.ndarray:
    """Build side-by-side comparison sheet with minimal darkroom labels."""
    if before_u8.shape != after_u8.shape:
        after_u8 = cv2.resize(after_u8, (before_u8.shape[1], before_u8.shape[0]), interpolation=cv2.INTER_AREA)
    h, w = before_u8.shape[:2]
    bar = max(4, w // 320)
    canvas = np.full((h, w * 2 + bar, 3), 18, dtype=np.uint8)
    canvas[:, :w] = before_u8
    canvas[:, w + bar :] = after_u8
    im = Image.fromarray(canvas)
    draw = ImageDraw.Draw(im)
    font = _load_font(max(13, min(28, w // 42)))
    for x, text in ((12, label_left), (w + bar + 12, label_right)):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle((x - 4, 8, x + tw + 8, 8 + th + 10), fill=(18, 20, 23))
        draw.text((x + 2, 12 - bbox[1]), text, font=font, fill=(247, 246, 242))
    return np.asarray(im, dtype=np.uint8)
