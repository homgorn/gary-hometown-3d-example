#!/usr/bin/env python3
"""Cross-platform launcher for gary-hometown-3d (Windows, macOS, Linux).

Replaces bash-only `./bl` so Windows PowerShell/CMD users can run Blender 5.2
workflows identically:
    python bl.py preview --mods house_in,hall --cam 0,4.52,1.22 --look -0.03,3.65,0.98 --res 480x270 --spp 16 --out out/table.jpg
    python bl.py shots   --frames 60,720,960 --res 960x540 --spp 64 --out out/shots
    python bl.py open    laojia.blend
    python bl.py run     script.py arg1 arg2
    python bl.py cloud | cloudshots | sh ...
    python bl.py which   (prints detected Blender path)

MIT License - Copyright (c) 2026 Gary (曹淦) & RealPhone Lab contributors.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def find_python() -> str:
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python"):
        cand = ROOT / rel
        if cand.is_file():
            return str(cand)
    return os.environ.get("PYTHON") or sys.executable


def find_blender() -> str:
    env_b = os.environ.get("BLENDER")
    if env_b and Path(env_b).is_file():
        return env_b

    candidates: list[Path] = [
        ROOT / "Blender.app" / "Contents" / "MacOS" / "Blender",
        Path("/Applications/Blender.app/Contents/MacOS/Blender"),
    ]
    which_b = shutil.which("blender")
    if which_b:
        candidates.append(Path(which_b))

    if os.name == "nt":
        for base_env in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            base = os.environ.get(base_env)
            if not base:
                continue
            bf = Path(base) / "Blender Foundation"
            if bf.is_dir():
                for found in sorted(bf.glob("Blender*/blender.exe"), reverse=True):
                    candidates.append(found)

    for cand in candidates:
        if cand.is_file():
            return str(cand)

    raise FileNotFoundError(
        "Blender 5.2 LTS not found. Install Blender 5.2 or set BLENDER=/path/to/blender."
    )


def _flag_value(args: list[str], flag: str, fallback: str = "") -> str:
    for i, item in enumerate(args):
        if item == flag and i + 1 < len(args):
            return args[i + 1]
    return fallback


@contextmanager
def blender_lock(name: str = "hometown_bl.lock"):
    """Cross-platform single-instance lock directory using OS temp dir."""
    lock_dir = Path(tempfile.gettempdir()) / name
    pid_file = lock_dir / "pid"
    waited = 0
    while True:
        try:
            lock_dir.mkdir(parents=False, exist_ok=False)
            break
        except FileExistsError:
            stale = False
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
                if pid <= 0:
                    stale = True
                elif os.name != "nt":
                    os.kill(pid, 0)
            except (ValueError, OSError):
                stale = True
            if stale:
                shutil.rmtree(lock_dir, ignore_errors=True)
                continue
            time.sleep(1)
            waited += 1
            if waited % 60 == 0:
                print(f"Waiting for active Blender render ({waited}s)...", file=sys.stderr)
    try:
        pid_file.write_text(str(os.getpid()), encoding="utf-8")
        yield
    finally:
        shutil.rmtree(lock_dir, ignore_errors=True)


def _run_blender(blender: str, script: Path, script_args: list[str]) -> tuple[int, str]:
    cmd = [
        blender,
        "-b",
        "--factory-startup",
        "--python-exit-code",
        "3",
        "-P",
        str(script),
        "--",
        *script_args,
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, (proc.stdout or "") + "\n" + (proc.stderr or "")


def _print_brief(log_text: str) -> None:
    prefixes = ("BUILD", "OBJECTS", "RENDER", "NOTE")
    lines = []
    for line in log_text.splitlines():
        if "ALSA" in line:
            continue
        if line.startswith(prefixes) or "Error" in line or "Traceback" in line or line.lstrip().startswith('File "'):
            lines.append(line)
    for line in lines[:60]:
        print(line)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0

    cmd, rest = args[0], args[1:]
    py = find_python()

    if cmd in ("cloud", "cloudshots", "sh"):
        extra = ["shots", *rest] if cmd == "cloudshots" else (["sh", *rest] if cmd == "sh" else rest)
        return subprocess.call([py, str(ROOT / "tools" / "rp.py"), *extra], cwd=str(ROOT))

    if cmd == "which":
        print(find_blender())
        return 0

    blender = find_blender()
    if cmd == "open":
        return subprocess.call([blender, *rest], cwd=str(ROOT))

    with blender_lock():
        if cmd == "preview":
            out = _flag_value(rest, "--out")
            ev = _flag_value(rest, "--ev", "0")
            if not out:
                print("ERROR: preview requires --out <path>", file=sys.stderr)
                return 2
            fd, exr_name = tempfile.mkstemp(suffix=".exr", prefix="hometown_")
            os.close(fd)
            exr_path = Path(exr_name)
            try:
                rc, log = _run_blender(blender, ROOT / "tools" / "preview.py", [*rest, "--exr", str(exr_path)])
                _print_brief(log)
                if rc == 0 and exr_path.is_file():
                    tm_rc = subprocess.call([py, str(ROOT / "tools" / "tonemap.py"), str(exr_path), out, ev], cwd=str(ROOT))
                    if tm_rc != 0:
                        return tm_rc
                elif rc != 0:
                    print("\n".join(log.splitlines()[-20:]), file=sys.stderr)
                return rc
            finally:
                exr_path.unlink(missing_ok=True)

        if cmd == "shots":
            out = _flag_value(rest, "--out")
            ev = _flag_value(rest, "--ev", "0")
            frames_raw = _flag_value(rest, "--frames", "1")
            if not out:
                print("ERROR: shots requires --out <dir>", file=sys.stderr)
                return 2
            out_dir = Path(out).resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            rc, log = _run_blender(blender, ROOT / "tools" / "shots.py", [*rest, "--exr", str(out_dir / "f.exr")])
            _print_brief(log)
            if rc == 0:
                frames = [x.strip() for x in frames_raw.split(",") if x.strip()]
                multi = len(frames) > 1
                for fr in frames:
                    tag = f"f{int(fr):05d}"
                    src = out_dir / (f"f_{tag[1:]}.exr" if multi else "f.exr")
                    dst_exr = out_dir / f"{tag}.exr"
                    if src.is_file():
                        src.replace(dst_exr)
                        subprocess.call([py, str(ROOT / "tools" / "tonemap.py"), str(dst_exr), str(out_dir / f"{tag}.jpg"), ev], cwd=str(ROOT))
            else:
                print("\n".join(log.splitlines()[-20:]), file=sys.stderr)
            return rc

        if cmd == "run":
            if not rest:
                print("ERROR: run requires <script.py> [args...]", file=sys.stderr)
                return 2
            script = Path(rest[0])
            rc, log = _run_blender(blender, script, rest[1:])
            skip = ("Fra:", "Saved:", "Info: ", " Time:")
            for line in log.splitlines():
                if line.strip() and not line.startswith(skip):
                    print(line)
            return rc

    print(f"Unknown command: {cmd}\n\n{__doc__.strip()}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
