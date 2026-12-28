#!/usr/bin/env python3
"""CLI helper for the interview-scope-zh skill (stdlib-only, outputs written to files)."""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path


def parse_timestamp(ts: str) -> float:
    parts = [float(p) for p in ts.strip().split(":")]
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    raise ValueError(f"Invalid timestamp: {ts}")


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required binary '{name}' not found on PATH.")
    return path


def cmd_slice(args: argparse.Namespace) -> None:
    ytdlp = require_bin("yt-dlp")
    require_bin("ffmpeg")
    start_s = parse_timestamp(args.start)
    end_s = parse_timestamp(args.end)
    if end_s <= start_s:
        raise ValueError(f"--end ({args.end}) must be greater than --start ({args.start})")

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Remove extension for yt-dlp template with merge-output-format mp4
    out_tpl = str(out_path.with_suffix(".%(ext)s"))

    env = os.environ.copy()
    cmd = [ytdlp]
    if args.proxy:
        env["http_proxy"] = args.proxy
        env["https_proxy"] = args.proxy
        cmd += ["--proxy", args.proxy]
    if args.cookies:
        cmd += ["--cookies", str(Path(args.cookies).expanduser().resolve())]
    elif args.cookies_from_browser:
        cmd += ["--cookies-from-browser", args.cookies_from_browser]

    cmd += [
        "--download-sections", f"*{args.start}-{args.end}",
        "--merge-output-format", "mp4",
        "-f", f"bestvideo[height<={args.max_height}][ext=mp4]+bestaudio[ext=m4a]/best[height<={args.max_height}]",
        "-o", out_tpl,
        args.url,
    ]
    res = subprocess.run(cmd, env=env, text=True, capture_output=True)
    if res.returncode != 0:
        sys.stderr.write(res.stderr[-2000:] + "\n")
        raise RuntimeError(f"yt-dlp failed with exit code {res.returncode}")

    final_file = out_path if out_path.exists() else next(out_path.parent.glob(out_path.stem + ".mp4"), None)
    if not final_file:
        raise RuntimeError(f"Expected output MP4 not found near {out_path}")
    print(f"Success! Sliced clip written to: {final_file} ({final_file.stat().st_size / 1e6:.2f} MB)")


def cmd_summarize(args: argparse.Namespace) -> None:
    in_path = Path(args.analysis).expanduser().resolve()
    if not in_path.exists():
        raise FileNotFoundError(f"Analysis JSON not found: {in_path}")
    data = json.loads(in_path.read_text(encoding="utf-8"))

    audio = data.get("audio", {})
    vfs = data.get("video_frames", [])
    segs = data.get("transcript_segments", [])
    highlights = data.get("highlights", [])
    det = [f for f in vfs if f.get("face")]
    tilts = [abs(f["tilt_deg"]) for f in det if f.get("tilt_deg") is not None]
    flows = [f["mouth_flow"] for f in det if f.get("mouth_flow") is not None]

    summary = {
        "meta": data.get("meta", {}),
        "duration_sec": audio.get("duration"),
        "transcript_line_count": len(segs),
        "median_pitch_hz": audio.get("median_pitch_hz"),
        "max_pitch_hz": audio.get("max_pitch_hz"),
        "quiet_interval_count": len(audio.get("quiet_intervals", [])),
        "face_detected_frames": len(det),
        "total_frames": len(vfs),
        "face_coverage_pct": round(100.0 * len(det) / max(1, len(vfs)), 1),
        "median_abs_tilt_deg": round(statistics.median(tilts), 1) if tilts else None,
        "max_abs_tilt_deg": round(max(tilts), 1) if tilts else None,
        "mean_mouth_flow_px": round(statistics.mean(flows), 2) if flows else None,
        "highlights": highlights,
        "transcript_preview": [
            {"start": s["start"], "end": s["end"], "text": s["text"]}
            for s in segs[:200]
        ],
    }

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Success! Summary written to: {out_path}")


def cmd_transcode_ppt(args: argparse.Namespace) -> None:
    ffmpeg = require_bin("ffmpeg")
    in_path = Path(args.input).expanduser().resolve()
    if not in_path.exists():
        raise FileNotFoundError(f"Input video not found: {in_path}")
    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg, "-y", "-i", str(in_path),
        "-c:v", "libx264", "-profile:v", "main", "-level", "3.1",
        "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", str(args.crf),
        "-tag:v", "avc1",
        "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
        "-movflags", "+faststart",
        str(out_path),
    ]
    res = subprocess.run(cmd, text=True, capture_output=True)
    if res.returncode != 0:
        sys.stderr.write(res.stderr[-2000:] + "\n")
        raise RuntimeError(f"ffmpeg failed with exit code {res.returncode}")
    print(f"Success! PPT-compatible MP4 written to: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="interview-scope-zh CLI helper")
    sub = p.add_subparsers(dest="command", required=True)

    p_slice = sub.add_parser("slice", help="Slice a time range from YouTube/URL via yt-dlp")
    p_slice.add_argument("--url", required=True, help="Video URL")
    p_slice.add_argument("--start", required=True, help="Start time (MM:SS or HH:MM:SS)")
    p_slice.add_argument("--end", required=True, help="End time (MM:SS or HH:MM:SS)")
    p_slice.add_argument("--max-height", type=int, default=1080, help="Max video height (default: 1080)")
    p_slice.add_argument("--proxy", default=None, help="Optional HTTP/SOCKS proxy URL")
    p_slice.add_argument("--cookies", default=None, help="Optional Netscape cookies.txt path")
    p_slice.add_argument("--cookies-from-browser", default=None, help="Optional browser name (chrome/safari/firefox)")
    p_slice.add_argument("--output", required=True, help="Output MP4 file path")
    p_slice.set_defaults(func=cmd_slice)

    p_sum = sub.add_parser("summarize", help="Summarize analysis.json metrics and highlights")
    p_sum.add_argument("--analysis", required=True, help="Input *_analysis.json path")
    p_sum.add_argument("--output", required=True, help="Output summary JSON path")
    p_sum.set_defaults(func=cmd_summarize)

    p_tr = sub.add_parser("transcode-ppt", help="Transcode MP4 to PowerPoint/WPS/Keynote compatible H.264/AAC")
    p_tr.add_argument("--input", required=True, help="Input MP4 path")
    p_tr.add_argument("--output", required=True, help="Output MP4 path")
    p_tr.add_argument("--crf", type=int, default=24, help="x264 CRF quality (default: 24)")
    p_tr.set_defaults(func=cmd_transcode_ppt)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
