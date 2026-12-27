"""RunPod Serverless Worker — Photo -> PBR 3D .glb via Microsoft TRELLIS.2-4B (MIT).

Env vars (configure on RunPod Endpoint):
  R2_ENDPOINT_URL, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET, PUBLIC_R2_BASE_URL
  TRELLIS_MODEL_ID (default: microsoft/TRELLIS.2-4B)
"""
from __future__ import annotations

import ipaddress
import os
import tempfile
import time
import urllib.parse
from pathlib import Path
from typing import Any

_PIPELINE = None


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


def _download_image(url: str, dest: Path, max_bytes: int = 20 * 1024 * 1024) -> None:
    import requests

    safe_url = validate_https_url(url)
    with requests.get(safe_url, stream=True, timeout=30) as resp:
        resp.raise_for_status()
        total = 0
        with dest.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 256):
                if not chunk:
                    continue
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError("Input image exceeds 20 MB limit")
                fh.write(chunk)


def _upload_to_r2(local_path: Path, object_key: str, content_type: str) -> str:
    import boto3

    endpoint = os.environ["R2_ENDPOINT_URL"]
    bucket = os.environ["R2_BUCKET"]
    public_base = os.environ["PUBLIC_R2_BASE_URL"].rstrip("/")
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )
    s3.upload_file(str(local_path), bucket, object_key, ExtraArgs={"ContentType": content_type})
    return f"{public_base}/{object_key}"


def _load_pipeline():
    global _PIPELINE
    if _PIPELINE is None:
        import torch
        from trellis2.pipelines import Trellis2ImageTo3DPipeline  # type: ignore

        model_id = os.environ.get("TRELLIS_MODEL_ID", "microsoft/TRELLIS.2-4B")
        pipe = Trellis2ImageTo3DPipeline.from_pretrained(model_id)
        pipe.to("cuda" if torch.cuda.is_available() else "cpu")
        _PIPELINE = pipe
    return _PIPELINE


def _run_trellis(image_path: Path, glb_path: Path, seed: int, decimation_target: int, texture_size: int) -> dict[str, Any]:
    import o_voxel  # type: ignore
    from PIL import Image

    pipe = _load_pipeline()
    img = Image.open(image_path).convert("RGBA")
    outputs = pipe.run(img, seed=seed)
    mesh = outputs["mesh"] if isinstance(outputs, dict) else outputs[0]
    glb_bytes = o_voxel.postprocess.to_glb(
        vertices=mesh.vertices,
        faces=mesh.faces,
        attr_volume=mesh.attrs,
        coords=mesh.coords,
        attr_layout=mesh.layout,
        voxel_size=mesh.voxel_size,
        aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
        decimation_target=decimation_target,
        texture_size=texture_size,
        remesh=True,
        remesh_band=2,
    )
    if isinstance(glb_bytes, (bytes, bytearray)):
        glb_path.write_bytes(glb_bytes)
    elif hasattr(glb_bytes, "export"):
        glb_bytes.export(str(glb_path))
    else:
        raise RuntimeError("Unexpected output from o_voxel.postprocess.to_glb")
    return {"bytes": glb_path.stat().st_size}


def handler(
    job: dict[str, Any],
    *,
    downloader=_download_image,
    generator=_run_trellis,
    uploader=_upload_to_r2,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    inp = job.get("input") or {}
    image_url = inp.get("image_url", "")
    job_id = str(inp.get("job_id") or job.get("id") or "job")
    seed = int(inp.get("seed", 42))
    decimation_target = max(10_000, min(500_000, int(inp.get("decimation_target", 200_000))))
    texture_size = int(inp.get("texture_size", 2048))
    if texture_size not in (1024, 2048, 4096):
        texture_size = 2048

    validate_https_url(image_url)

    with tempfile.TemporaryDirectory(prefix="trellis2_") as tmp:
        src = Path(tmp) / "input.png"
        dst = Path(tmp) / f"{job_id}.glb"
        downloader(image_url, src)
        gen_meta = generator(src, dst, seed, decimation_target, texture_size)
        key = f"glb/{job_id}.glb"
        glb_url = uploader(dst, key, "model/gltf-binary")

    return {
        "kind": "glb",
        "glb_url": glb_url,
        "size_bytes": int(gen_meta.get("bytes", 0)),
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "license": "MIT (microsoft/TRELLIS.2)",
    }


if __name__ == "__main__":
    import runpod  # type: ignore

    runpod.serverless.start({"handler": handler})
