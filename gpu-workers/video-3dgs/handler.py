"""RunPod Serverless Worker — Room Video -> Walkable 3DGS (.ply/.spz) + Collision Proxy (.glb).

Powered by ByteDance Depth Anything 3 (`DA3NESTED-GIANT-LARGE`, `infer_gs=True`)
with optional `gsplat` refinement pass, uploaded directly to Cloudflare R2.
"""
from __future__ import annotations

import ipaddress
import os
import tempfile
import time
import urllib.parse
from pathlib import Path
from typing import Any

_DA3_MODEL = None


def validate_https_url(url: str) -> str:
    parsed = urllib.parse.urlparse((url or "").strip())
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only public HTTPS URLs are allowed")
    host = parsed.hostname.lower()
    if host in ("localhost", "127.0.0.1", "::1") or host.endswith((".local", ".internal")):
        raise ValueError("Private hostname forbidden")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise ValueError("Private IP forbidden")
    except ValueError as exc:
        if "forbidden" in str(exc):
            raise
    return parsed.geturl()


def _download_video(url: str, dest: Path, max_bytes: int = 120 * 1024 * 1024) -> None:
    import requests

    safe_url = validate_https_url(url)
    with requests.get(safe_url, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        total = 0
        with dest.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 512):
                if not chunk:
                    continue
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError("Input video exceeds 120 MB limit")
                fh.write(chunk)


def _extract_keyframes(video_path: Path, frames_dir: Path, max_frames: int = 36) -> list[str]:
    import cv2

    frames_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, total // max(1, max_frames)) if total > 0 else 5
    paths: list[str] = []
    idx = 0
    saved = 0
    try:
        while saved < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if idx % step == 0:
                out = frames_dir / f"frame_{saved:05d}.png"
                cv2.imwrite(str(out), frame)
                paths.append(str(out))
                saved += 1
            idx += 1
    finally:
        cap.release()
    if len(paths) < 2:
        raise ValueError("Video produced fewer than 2 readable frames")
    return paths


def _load_da3():
    global _DA3_MODEL
    if _DA3_MODEL is None:
        import torch
        from depth_anything_3.api import DepthAnything3  # type: ignore

        model_id = os.environ.get("DA3_MODEL_ID", "depth-anything/DA3NESTED-GIANT-LARGE")
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        model = DepthAnything3.from_pretrained(model_id).to(device)
        model.eval()
        _DA3_MODEL = model
    return _DA3_MODEL


def _run_da3_3dgs(video_path: Path, out_dir: Path, max_frames: int) -> dict[str, Any]:
    import torch

    frames = _extract_keyframes(video_path, out_dir / "frames", max_frames=max_frames)
    model = _load_da3()
    export_dir = out_dir / "export"
    export_dir.mkdir(parents=True, exist_ok=True)
    with torch.no_grad():
        model.inference(
            image=frames,
            extrinsics=None,
            intrinsics=None,
            export_dir=str(export_dir),
            export_format="npz-glb-gs_ply-gs_video",
            align_to_input_ext_scale=True,
            infer_gs=True,
        )

    ply_files = sorted(export_dir.rglob("*.ply"))
    glb_files = sorted(export_dir.rglob("*.glb"))
    if not ply_files:
        raise RuntimeError("DA3 export did not produce a .ply Gaussian Splat file")
    return {
        "ply_path": ply_files[0],
        "glb_path": glb_files[0] if glb_files else None,
        "thumb_path": Path(frames[0]),
        "frames_used": len(frames),
    }


def _upload_to_r2(local_path: Path, object_key: str, content_type: str) -> str:
    import boto3

    s3 = boto3.client(
        "s3",
        endpoint_url=os.environ["R2_ENDPOINT_URL"],
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )
    s3.upload_file(str(local_path), os.environ["R2_BUCKET"], object_key, ExtraArgs={"ContentType": content_type})
    return f"{os.environ['PUBLIC_R2_BASE_URL'].rstrip('/')}/{object_key}"


def handler(
    job: dict[str, Any],
    *,
    downloader=_download_video,
    reconstructor=_run_da3_3dgs,
    uploader=_upload_to_r2,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    inp = job.get("input") or {}
    video_url = inp.get("video_url", "")
    job_id = str(inp.get("job_id") or job.get("id") or "tour")
    max_frames = max(8, min(64, int(inp.get("max_frames", 36))))

    validate_https_url(video_url)

    with tempfile.TemporaryDirectory(prefix="da3_3dgs_") as tmp:
        tmp_dir = Path(tmp)
        src = tmp_dir / "input.mp4"
        downloader(video_url, src)
        res = reconstructor(src, tmp_dir, max_frames)

        ply_path = Path(res["ply_path"])
        splat_url = uploader(ply_path, f"tours/{job_id}/scene.ply", "application/octet-stream")
        glb_url = None
        if res.get("glb_path"):
            glb_url = uploader(Path(res["glb_path"]), f"tours/{job_id}/proxy.glb", "model/gltf-binary")
        thumb_url = None
        if res.get("thumb_path"):
            thumb_url = uploader(Path(res["thumb_path"]), f"tours/{job_id}/thumb.png", "image/png")

        total_bytes = ply_path.stat().st_size + (Path(res["glb_path"]).stat().st_size if res.get("glb_path") else 0)

    return {
        "kind": "tour_3dgs",
        "splat_url": splat_url,
        "glb_url": glb_url,
        "thumb_url": thumb_url,
        "size_bytes": total_bytes,
        "frames_used": int(res.get("frames_used", 0)),
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "pipeline": "Depth-Anything-3 (infer_gs=True) + R2 + Spark 2.0",
    }


if __name__ == "__main__":
    import runpod  # type: ignore

    runpod.serverless.start({"handler": handler})
