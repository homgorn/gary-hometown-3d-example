#!/usr/bin/env python3
"""Cross-platform launcher for video-to-scene (Windows, macOS, Linux).

Replaces bash-only `video-to-scene/v2s` with identical commands:
    python v2s.py match   examples/cafe_match.json --draw out/match.jpg
    python v2s.py overlay cafe s1_cafe
    python v2s.py preview --cam s1_cafe --res 640x360 --spp 32 --out out/a.jpg
    python v2s.py film    --walk walk --save out/cafe_walk.blend
    python v2s.py render  out/cafe_walk.blend out/walk 1-240 --res 640x360
    python v2s.py grade   film out/walk out/walk.mp4 --set cafe --fps 24
    python v2s.py export  out/cafe.glb
    python v2s.py walkmap ...
    python v2s.py run     script.py arg1 arg2

MIT License - Copyright (c) 2026 Gary (曹淦) & RealPhone Lab contributors.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2S_ROOT = ROOT / "video-to-scene"
sys.path.insert(0, str(ROOT))
import bl as bl_launcher  # noqa: E402


def _flag_value(args: list[str], flag: str, fallback: str = "") -> str:
    for i, item in enumerate(args):
        if item == flag and i + 1 < len(args):
            return args[i + 1]
    return fallback


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0

    cmd, rest = args[0], args[1:]
    py = bl_launcher.find_python()
    env = {**os.environ, "V2S_ROOT": str(V2S_ROOT)}
    (V2S_ROOT / "out").mkdir(parents=True, exist_ok=True)

    direct = {
        "match": V2S_ROOT / "tools" / "match_camera.py",
        "overlay": V2S_ROOT / "tools" / "overlay.py",
        "grade": V2S_ROOT / "tools" / "grade.py",
        "walkmap": V2S_ROOT / "tools" / "walk.py",
    }
    if cmd in direct:
        return subprocess.call([py, str(direct[cmd]), *rest], cwd=str(V2S_ROOT), env=env)

    blender = bl_launcher.find_blender()

    def run_v2s_blender(script: Path, script_args: list[str]) -> tuple[int, str]:
        proc = subprocess.run(
            [blender, "-b", "--factory-startup", "--python-exit-code", "3", "-P", str(script), "--", *script_args],
            cwd=str(V2S_ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return proc.returncode, (proc.stdout or "") + "\n" + (proc.stderr or "")

    def brief(log_text: str) -> None:
        prefixes = ("BUILD", "RENDER", "NOTE", "FRAME")
        lines = [
            ln for ln in log_text.splitlines()
            if "ALSA" not in ln and (ln.startswith(prefixes) or "Error" in ln or "Traceback" in ln or ln.lstrip().startswith('File "'))
        ]
        for ln in lines[:60]:
            print(ln)

    with bl_launcher.blender_lock():
        if cmd == "preview":
            out = _flag_value(rest, "--out")
            set_name = _flag_value(rest, "--set", "cafe")
            cam = _flag_value(rest, "--cam", "s1_cafe")
            ev = _flag_value(rest, "--ev", "0")
            if not out:
                print("ERROR: preview requires --out <path>", file=sys.stderr)
                return 2
            fd, exr_name = tempfile.mkstemp(suffix=".exr", prefix="v2s_")
            os.close(fd)
            exr_path = Path(exr_name)
            try:
                rc, log = run_v2s_blender(V2S_ROOT / "tools" / "preview.py", [*rest, "--exr", str(exr_path)])
                brief(log)
                if rc == 0 and exr_path.is_file():
                    return subprocess.call(
                        [py, str(V2S_ROOT / "tools" / "grade.py"), "still", str(exr_path), out, "--set", set_name, "--cam", cam, "--ev", ev],
                        cwd=str(V2S_ROOT),
                        env=env,
                    )
                if rc != 0:
                    print("\n".join(log.splitlines()[-20:]), file=sys.stderr)
                return rc
            finally:
                exr_path.unlink(missing_ok=True)

        if cmd in ("film", "render"):
            rc, log = run_v2s_blender(V2S_ROOT / "tools" / ("film.py" if cmd == "film" else "frames.py"), rest)
            brief(log)
            if rc != 0:
                print("\n".join(log.splitlines()[-20:]), file=sys.stderr)
            return rc

        if cmd == "export":
            if not rest:
                print("ERROR: export requires <out.glb>", file=sys.stderr)
                return 2
            rc, log = run_v2s_blender(V2S_ROOT / "tools" / "export.py", rest)
            brief(log)
            if rc == 0:
                return subprocess.call([py, str(V2S_ROOT / "tools" / "glbcheck.py"), rest[0]], cwd=str(V2S_ROOT), env=env)
            print("\n".join(log.splitlines()[-20:]), file=sys.stderr)
            return rc

        if cmd == "run":
            if not rest:
                print("ERROR: run requires <script.py> [args...]", file=sys.stderr)
                return 2
            rc, log = run_v2s_blender(Path(rest[0]), rest[1:])
            skip = ("Fra:", "Saved:", "Info: ", " Time:")
            for ln in log.splitlines():
                if ln.strip() and not ln.startswith(skip):
                    print(ln)
            return rc

    print(f"Unknown command: {cmd}\n\n{__doc__.strip()}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
