"""Streaming ffmpeg video processor for RealPhone Lab (argv-only, no shell=True).

MIT License - Copyright (c) 2026 RealPhone Lab & Gary (曹淦).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from .pipeline import PhoneProcessor, process_sdr_array
from .presets import get_preset


class VideoLimitError(ValueError):
    """Raised when input video exceeds duration/dimension limits."""


def find_ffmpeg_bin(name: str) -> str:
    env_key = name.upper()
    candidate = os.environ.get(env_key) or shutil.which(name)
    if candidate and Path(candidate).is_file():
        return candidate
    raise FileNotFoundError(
        f"{name} not found. Install ffmpeg or set {env_key}=/path/to/{name}."
    )


def probe_video(path: Path | str) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Video file not found: {p}")
    ffprobe = find_ffmpeg_bin("ffprobe")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(p),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    info = json.loads(proc.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise ValueError(f"No video stream found in {p}")
    has_audio = any(s.get("codec_type") == "audio" for s in streams)

    rate_raw = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "24/1"
    if "/" in rate_raw:
        num, den = rate_raw.split("/", 1)
        fps = float(num) / max(float(den), 1.0)
    else:
        fps = float(rate_raw)
    if not np.isfinite(fps) or fps <= 0.1:
        fps = 24.0

    duration = float(info.get("format", {}).get("duration") or v_stream.get("duration") or 0.0)
    return {
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "fps": round(fps, 3),
        "duration": round(duration, 3),
        "has_audio": has_audio,
    }


def _target_size(w: int, h: int, max_edge: int) -> tuple[int, int]:
    scale = min(1.0, float(max_edge) / float(max(w, h))) if max_edge > 0 else 1.0
    tw = max(64, int(round(w * scale)))
    th = max(64, int(round(h * scale)))
    return tw - (tw % 2), th - (th % 2)


def process_video_file(
    src: Path | str,
    dst: Path | str,
    preset_id: str = "pixel8_walk",
    seed: int = 42,
    strength: float = 1.0,
    ev: float | None = None,
    max_sec: float = 15.0,
    max_edge: int = 1080,
    recompress: bool = True,
) -> dict[str, Any]:
    """Stream video through PhoneProcessor and encode phone-style H.264 MP4 via ffmpeg."""
    t0 = time.perf_counter()
    preset = get_preset(preset_id)
    meta = probe_video(src)
    if max_sec > 0 and meta["duration"] > max_sec + 0.15:
        raise VideoLimitError(
            f"Video duration {meta['duration']:.2f}s exceeds limit {max_sec:.1f}s"
        )

    ffmpeg = find_ffmpeg_bin("ffmpeg")
    src_p = Path(src)
    dst_p = Path(dst)
    dst_p.parent.mkdir(parents=True, exist_ok=True)
    tw, th = _target_size(meta["width"], meta["height"], max_edge)
    fps = meta["fps"]
    frame_bytes = tw * th * 3

    dec_cmd = [
        ffmpeg,
        "-v",
        "error",
        "-i",
        str(src_p),
        "-vf",
        f"scale={tw}:{th}:flags=area",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    enc_args = [
        ffmpeg,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{tw}x{th}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if meta["has_audio"]:
        enc_args += ["-i", str(src_p), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "128k", "-shortest"]

    bitrate = "8M" if recompress else "14M"
    enc_args += [
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-preset",
        "fast",
        "-b:v",
        bitrate,
        "-g",
        str(max(12, round(fps))),
        "-bf",
        "1",
        "-refs",
        "1",
        "-x264-params",
        "psy=0:aq-mode=0:trellis=0:me=hex:subme=4:weightp=0:mbtree=0",
        "-movflags",
        "+faststart",
        str(dst_p),
    ]

    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    enc = subprocess.Popen(enc_args, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    proc = PhoneProcessor(preset["phone"], tw, th, seed=seed)
    frames = 0
    try:
        assert dec.stdout is not None and enc.stdin is not None
        while True:
            chunk = dec.stdout.read(frame_bytes)
            if len(chunk) < frame_bytes:
                break
            frames += 1
            frame_rgb = np.frombuffer(chunk, dtype=np.uint8).reshape((th, tw, 3))
            out_rgb = process_sdr_array(
                frame_rgb,
                preset=preset,
                seed=seed,
                strength=strength,
                ev=ev,
                frame_index=frames,
                processor=proc,
            )
            enc.stdin.write(out_rgb.tobytes())
        enc.stdin.close()
        dec_rc = dec.wait()
        enc_rc = enc.wait()
        if dec_rc != 0:
            err = (dec.stderr.read() if dec.stderr else b"").decode("utf-8", errors="replace")
            raise RuntimeError(f"ffmpeg decode failed ({dec_rc}): {err.strip()}")
        if enc_rc != 0:
            err = (enc.stderr.read() if enc.stderr else b"").decode("utf-8", errors="replace")
            raise RuntimeError(f"ffmpeg encode failed ({enc_rc}): {err.strip()}")
    finally:
        for p_sub in (dec, enc):
            if p_sub.poll() is None:
                p_sub.kill()
                p_sub.wait()

    if frames == 0:
        raise RuntimeError("No video frames decoded from input")

    return {
        "input": str(src_p),
        "output": str(dst_p),
        "preset": preset["id"],
        "width": tw,
        "height": th,
        "fps": fps,
        "frames": frames,
        "has_audio": meta["has_audio"],
        "size_bytes": dst_p.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 1),
    }
