"""Offline unit tests for RunPod GPU worker handlers (TRELLIS.2 & DA3/3DGS)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_trellis2_handler_and_ssrf_guard():
    mod = _load_module("trellis2_handler", ROOT / "gpu-workers" / "trellis2" / "handler.py")

    with pytest.raises(ValueError):
        mod.validate_https_url("http://127.0.0.1/secret.png")
    with pytest.raises(ValueError):
        mod.validate_https_url("https://localhost/a.png")
    with pytest.raises(ValueError):
        mod.validate_https_url("file:///etc/passwd")

    uploaded = []

    def fake_dl(url, dest):
        dest.write_bytes(b"png")

    def fake_gen(src, dst, seed, dec, tex):
        dst.write_bytes(b"glTF" + b"\x00" * 32)
        return {"bytes": dst.stat().st_size}

    def fake_up(local_path, key, content_type):
        uploaded.append((key, content_type))
        return f"https://assets.r00m.ru/{key}"

    out = mod.handler(
        {"id": "j1", "input": {"image_url": "https://example.com/chair.png", "job_id": "abc123", "seed": 7}},
        downloader=fake_dl,
        generator=fake_gen,
        uploader=fake_up,
    )
    assert out["glb_url"] == "https://assets.r00m.ru/glb/abc123.glb"
    assert out["size_bytes"] == 36
    assert uploaded == [("glb/abc123.glb", "model/gltf-binary")]


def test_video_3dgs_handler_and_ssrf_guard():
    mod = _load_module("video_3dgs_handler", ROOT / "gpu-workers" / "video-3dgs" / "handler.py")

    with pytest.raises(ValueError):
        mod.validate_https_url("https://192.168.1.5/cam.mp4")

    uploaded = []

    def fake_dl(url, dest):
        dest.write_bytes(b"mp4")

    def fake_recon(src, out_dir, max_frames):
        ply = out_dir / "scene.ply"
        glb = out_dir / "proxy.glb"
        thm = out_dir / "thumb.png"
        ply.write_bytes(b"plydata123")
        glb.write_bytes(b"glbdata")
        thm.write_bytes(b"png")
        return {"ply_path": ply, "glb_path": glb, "thumb_path": thm, "frames_used": 24}

    def fake_up(local_path, key, content_type):
        uploaded.append(key)
        return f"https://assets.r00m.ru/{key}"

    out = mod.handler(
        {"id": "t1", "input": {"video_url": "https://example.com/room.mp4", "job_id": "tour99", "max_frames": 24}},
        downloader=fake_dl,
        reconstructor=fake_recon,
        uploader=fake_up,
    )
    assert out["splat_url"] == "https://assets.r00m.ru/tours/tour99/scene.ply"
    assert out["glb_url"] == "https://assets.r00m.ru/tours/tour99/proxy.glb"
    assert out["frames_used"] == 24
    assert len(uploaded) == 3
