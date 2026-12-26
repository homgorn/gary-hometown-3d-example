"""Optional Dockerized FastAPI backend for full Python RealPhone HD photo & video jobs.

MIT License - Copyright (c) 2026 RealPhone Lab & Gary (曹淦).
"""
from __future__ import annotations

import hmac
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask

from realphone.audit import audit_file
from realphone.pipeline import process_photo_file
from realphone.presets import list_presets
from realphone.video import VideoLimitError, process_video_file

MAX_UPLOAD_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", str(35 * 1024 * 1024)))
MAX_VIDEO_SEC = float(os.environ.get("MAX_VIDEO_SEC", "15.0"))
API_SECRET = os.environ.get("REALPHONE_API_SECRET", "")

app = FastAPI(title="RealPhone Lab API", version="0.1.0")


def verify_auth(authorization: str | None = Header(default=None)) -> None:
    if not API_SECRET:
        return
    expected = f"Bearer {API_SECRET}"
    if not authorization or not hmac.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing bearer token")


async def _save_upload(upload: UploadFile, dest: Path) -> None:
    total = 0
    with dest.open("wb") as out:
        while True:
            chunk = await upload.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="Upload exceeds size limit")
            out.write(chunk)
    if total == 0:
        raise HTTPException(status_code=400, detail="Empty upload")


@app.get("/health")
def health():
    return {"ok": True, "service": "realphone-api", "auth_required": bool(API_SECRET)}


@app.get("/v1/presets")
def get_presets(lang: str = "en"):
    return {"presets": list_presets(lang)}


@app.post("/v1/audit", dependencies=[Depends(verify_auth)])
async def v1_audit(file: UploadFile = File(...), scene: str = Form("auto"), lang: str = Form("en")):
    workdir = Path(tempfile.mkdtemp(prefix="rp_audit_"))
    try:
        suffix = Path(file.filename or "in.jpg").suffix or ".jpg"
        src = workdir / f"in{suffix}"
        await _save_upload(file, src)
        return JSONResponse(audit_file(src, scene=scene, lang=lang))
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


@app.post("/v1/photo", dependencies=[Depends(verify_auth)])
async def v1_photo(
    file: UploadFile = File(...),
    preset: str = Form("iphone14_day"),
    strength: float = Form(1.0),
    watermark: bool = Form(False),
    seed: int = Form(42),
):
    workdir = Path(tempfile.mkdtemp(prefix="rp_photo_"))
    try:
        suffix = Path(file.filename or "in.jpg").suffix or ".jpg"
        src = workdir / f"in{suffix}"
        dst = workdir / "out.jpg"
        await _save_upload(file, src)
        process_photo_file(src, dst, preset_id=preset, strength=strength, seed=seed, watermark=watermark, max_px=2560)
        return FileResponse(
            dst,
            media_type="image/jpeg",
            filename=f"realphone-{preset}.jpg",
            background=BackgroundTask(shutil.rmtree, workdir, True),
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        shutil.rmtree(workdir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/v1/video", dependencies=[Depends(verify_auth)])
async def v1_video(
    file: UploadFile = File(...),
    preset: str = Form("pixel8_walk"),
    strength: float = Form(1.0),
    seed: int = Form(42),
):
    workdir = Path(tempfile.mkdtemp(prefix="rp_video_"))
    try:
        suffix = Path(file.filename or "in.mp4").suffix or ".mp4"
        src = workdir / f"in{suffix}"
        dst = workdir / "out.mp4"
        await _save_upload(file, src)
        process_video_file(src, dst, preset_id=preset, strength=strength, seed=seed, max_sec=MAX_VIDEO_SEC, max_edge=1080)
        return FileResponse(
            dst,
            media_type="video/mp4",
            filename=f"realphone-{preset}.mp4",
            background=BackgroundTask(shutil.rmtree, workdir, True),
        )
    except VideoLimitError as exc:
        shutil.rmtree(workdir, ignore_errors=True)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (KeyError, ValueError, FileNotFoundError, RuntimeError) as exc:
        shutil.rmtree(workdir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
