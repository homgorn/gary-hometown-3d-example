"""CLI entrypoint: python -m realphone {photo,video,audit,presets,exr}."""
from __future__ import annotations

import argparse
import json
import sys

from .audit import SCENE_LABELS, audit_file, format_report
from .pipeline import process_exr_file, process_photo_file
from .presets import list_presets
from .video import VideoLimitError, process_video_file


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="realphone",
        description="RealPhone Lab — realistic smartphone look & quantitative realism audit (CPU-only).",
    )
    sp = ap.add_subparsers(dest="cmd", required=True)

    p_presets = sp.add_parser("presets", help="List available smartphone camera presets")
    p_presets.add_argument("--lang", default="en", choices=("en", "ru"))
    p_presets.add_argument("--json", action="store_true")

    p_photo = sp.add_parser("photo", help="Apply smartphone preset to SDR photo (JPG/PNG/WebP)")
    p_photo.add_argument("input")
    p_photo.add_argument("output")
    p_photo.add_argument("--preset", default="iphone14_day")
    p_photo.add_argument("--strength", type=float, default=1.0)
    p_photo.add_argument("--ev", type=float, default=None)
    p_photo.add_argument("--seed", type=int, default=42)
    p_photo.add_argument("--max-px", type=int, default=2560)
    p_photo.add_argument("--watermark", action="store_true")
    p_photo.add_argument("--compare", default=None)
    p_photo.add_argument("--quality", type=int, default=None)
    p_photo.add_argument("--json", action="store_true")

    p_audit = sp.add_parser("audit", help="Run 52-photo quantitative realism audit")
    p_audit.add_argument("input")
    p_audit.add_argument("--scene", default="auto", choices=tuple(SCENE_LABELS))
    p_audit.add_argument("--lang", default="en", choices=("en", "ru"))
    p_audit.add_argument("--json", action="store_true")

    p_video = sp.add_parser("video", help="Apply smartphone look to short video (MP4/MOV/WebM)")
    p_video.add_argument("input")
    p_video.add_argument("output")
    p_video.add_argument("--preset", default="pixel8_walk")
    p_video.add_argument("--strength", type=float, default=1.0)
    p_video.add_argument("--ev", type=float, default=None)
    p_video.add_argument("--seed", type=int, default=42)
    p_video.add_argument("--max-sec", type=float, default=15.0)
    p_video.add_argument("--max-edge", type=int, default=1080)
    p_video.add_argument("--no-recompress", action="store_true")
    p_video.add_argument("--json", action="store_true")

    p_exr = sp.add_parser("exr", help="Process linear Rec.709 EXR frame (requires OpenEXR)")
    p_exr.add_argument("input")
    p_exr.add_argument("output")
    p_exr.add_argument("--preset", default="iphone14_day")
    p_exr.add_argument("--ev", type=float, default=0.0)
    p_exr.add_argument("--seed", type=int, default=42)
    p_exr.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "presets":
            items = list_presets(args.lang)
            if args.json:
                print(json.dumps(items, ensure_ascii=False, indent=2))
            else:
                for it in items:
                    print(f"{it['id']:<16} {it['name']} (ISO {it['default_iso']})")
            return 0

        if args.cmd == "photo":
            res = process_photo_file(
                args.input,
                args.output,
                preset_id=args.preset,
                seed=args.seed,
                strength=args.strength,
                ev=args.ev,
                max_px=args.max_px,
                watermark=args.watermark,
                compare_path=args.compare,
                quality=args.quality,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"OK {res['output']} ({res['width']}x{res['height']}, {res['elapsed_ms']} ms)")
            return 0

        if args.cmd == "audit":
            rep = audit_file(args.input, scene=args.scene, lang=args.lang)
            print(json.dumps(rep, ensure_ascii=False, indent=2) if args.json else format_report(rep, lang=args.lang))
            return 0

        if args.cmd == "video":
            res = process_video_file(
                args.input,
                args.output,
                preset_id=args.preset,
                seed=args.seed,
                strength=args.strength,
                ev=args.ev,
                max_sec=args.max_sec,
                max_edge=args.max_edge,
                recompress=not args.no_recompress,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"OK {res['output']} ({res['frames']} frames, {res['elapsed_ms']} ms)")
            return 0

        if args.cmd == "exr":
            res = process_exr_file(args.input, args.output, preset_id=args.preset, seed=args.seed, ev=args.ev)
            print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"OK {res['output']} ({res['elapsed_ms']} ms)")
            return 0
    except (FileNotFoundError, KeyError, ValueError, ImportError, VideoLimitError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
