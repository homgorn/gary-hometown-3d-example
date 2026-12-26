"""Integration tests for RealPhone streaming video processor using ffmpeg."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from realphone.video import VideoLimitError, probe_video, process_video_file

HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


@pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg/ffprobe not installed")
def test_video_with_audio_and_silent_and_duration_limit(tmp_path: Path):
    with_audio = tmp_path / "in_audio.mp4"
    silent = tmp_path / "in_silent.mp4"
    too_long = tmp_path / "in_long.mp4"

    subprocess.check_call(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", "testsrc=duration=1.2:size=320x240:rate=15",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=1.2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(with_audio),
        ]
    )
    subprocess.check_call(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", "testsrc=duration=1.0:size=320x240:rate=15",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(silent),
        ]
    )
    subprocess.check_call(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", "color=c=gray:s=160x120:d=3.0:r=10",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(too_long),
        ]
    )

    out_a = tmp_path / "out_audio.mp4"
    res_a = process_video_file(with_audio, out_a, preset_id="pixel8_walk", max_sec=15.0, max_edge=480)
    assert out_a.exists() and res_a["frames"] >= 15 and res_a["has_audio"] is True
    assert probe_video(out_a)["has_audio"] is True

    out_s = tmp_path / "out_silent.mp4"
    res_s = process_video_file(silent, out_s, preset_id="messenger_2x", max_sec=15.0, max_edge=480)
    assert out_s.exists() and res_s["has_audio"] is False

    with pytest.raises(VideoLimitError):
        process_video_file(too_long, tmp_path / "nope.mp4", max_sec=1.5)
