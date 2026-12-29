#!/usr/bin/env python3
"""Extract representative diagnostic frames and a contact sheet from a rendered video.

Uses FFmpeg/ffprobe and writes evidence under renders/preview/diagnostics/<video-stem>/.
The tool never marks frames as reviewed; use --update-report only to replace the
report's frame_checks with new, not-reviewed evidence paths.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_checks import default_renders, resolve_inside  # noqa: E402
from validate_visual_qa import probe_video  # noqa: E402


def select_filter(frames: list[int]) -> str:
    return "select='" + "+".join(f"eq(n,{frame})" for frame in frames) + "'"


def evenly_spaced_frames(total_frames: int, count: int) -> list[int]:
    if total_frames < 1:
        raise ValueError("video contains no frames")
    if count < 2:
        raise ValueError("--count must be at least 2")
    frames: list[int] = []
    for index in range(count):
        frame = round(index * (total_frames - 1) / (count - 1))
        if frame not in frames:
            frames.append(frame)
    return frames


def run_checked(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()[-600:]
        raise RuntimeError(detail or f"command failed: {command[0]}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project root")
    parser.add_argument("--video", help="Rendered video path, relative to the project unless absolute")
    parser.add_argument("--frame", type=int, action="append", default=[], help="Explicit zero-based frame number (repeatable)")
    parser.add_argument("--count", type=int, default=6, help="Number of evenly spaced frames when --frame is omitted (default: 6)")
    parser.add_argument("--columns", type=int, help="Contact-sheet columns (default: min(3, frame count))")
    parser.add_argument("--update-report", action="store_true", help="Replace visual.frame_checks in the QA report with unreviewed entries for the new frames")
    args = parser.parse_args()

    project = args.project.resolve()
    if not project.is_dir():
        print(f"ERROR: project folder not found: {project}", file=sys.stderr)
        return 1
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        print("ERROR: ffmpeg and ffprobe are required for diagnostic frame extraction", file=sys.stderr)
        return 2

    try:
        config = json.loads((project / "project.config.json").read_text(encoding="utf-8"))
        report_path = project / "production" / "qa" / "visual-report.json"
        report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.is_file() else {}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read project config or QA report: {exc}", file=sys.stderr)
        return 1
    if not isinstance(config, dict):
        print("ERROR: project.config.json must be a JSON object", file=sys.stderr)
        return 1
    if args.update_report and (
        not isinstance(report, dict) or report.get("schema_version") != 2 or report.get("project_id") != project.name
    ):
        print("ERROR: --update-report requires a schema_version 2 QA report matching this project", file=sys.stderr)
        return 1

    if args.video:
        try:
            video_path, video_rel = resolve_inside(project, args.video, "video")
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    else:
        candidates: list[str] = []
        if isinstance(report, dict) and isinstance(report.get("render_file"), str):
            candidates.append(report["render_file"])
        candidates.extend(default_renders(config))
        existing = None
        for candidate in dict.fromkeys(candidates):
            try:
                path, relative = resolve_inside(project, candidate, "video")
            except ValueError:
                continue
            if path.is_file():
                existing = (path, relative)
                break
        if existing is None:
            print("ERROR: no rendered video found; pass --video PATH", file=sys.stderr)
            return 1
        video_path, video_rel = existing
    if not video_path.is_file() or video_path.stat().st_size == 0:
        print(f"ERROR: video not found or empty: {video_rel}", file=sys.stderr)
        return 1

    try:
        probe = probe_video(video_path)
    except (RuntimeError, ValueError, subprocess.CalledProcessError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot probe video: {exc}", file=sys.stderr)
        return 1
    fps = float(probe.get("fps") or 0)
    if fps <= 0:
        print("ERROR: video reports no usable frame rate", file=sys.stderr)
        return 1
    total_frames = probe.get("frame_count") or max(1, round(float(probe.get("duration_seconds") or 0) * fps))
    if args.frame:
        frames = list(dict.fromkeys(args.frame))
        if any(frame < 0 or frame >= total_frames for frame in frames):
            print(f"ERROR: frame numbers must be between 0 and {total_frames - 1}", file=sys.stderr)
            return 1
    else:
        if args.count < 2:
            print("ERROR: --count must be at least 2", file=sys.stderr)
            return 1
        frames = evenly_spaced_frames(total_frames, args.count)
    frames = sorted(frames)
    columns = args.columns if args.columns is not None else min(3, len(frames))
    if columns < 1:
        print("ERROR: --columns must be at least 1", file=sys.stderr)
        return 1
    rows = math.ceil(len(frames) / columns)

    out_dir = project / "renders" / "preview" / "diagnostics" / video_path.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame-*.png"):
        old.unlink()

    temp_dir = Path(tempfile.mkdtemp(prefix="qa-frames-"))
    try:
        pattern = temp_dir / "frame-%04d.png"
        run_checked([
            ffmpeg, "-y", "-v", "error", "-i", str(video_path),
            "-vf", select_filter(frames), "-vsync", "vfr", str(pattern),
        ])
        extracted = sorted(temp_dir.glob("frame-*.png"))
        if len(extracted) != len(frames):
            raise RuntimeError(f"expected {len(frames)} frames, extracted {len(extracted)}")
        frame_entries: list[dict] = []
        for frame, source in zip(frames, extracted):
            target = out_dir / f"frame-{frame:05d}.png"
            shutil.copy2(source, target)
            target_rel = target.resolve().relative_to(project).as_posix()
            frame_entries.append({
                "frame": frame,
                "time_seconds": round(frame / fps, 4),
                "image": target_rel,
            })

        contact_sheet = out_dir / "contact-sheet.png"
        filter_chain = (
            f"{select_filter(frames)},"
            "scale=480:360:force_original_aspect_ratio=decrease,"
            "pad=480:360:(ow-iw)/2:(oh-ih)/2:color=0x101827,"
            f"tile={columns}x{rows}:padding=8:margin=8:color=0x101827"
        )
        run_checked([
            ffmpeg, "-y", "-v", "error", "-i", str(video_path),
            "-vf", filter_chain, "-frames:v", "1", "-update", "1", str(contact_sheet),
        ])
    except (RuntimeError, OSError) as exc:
        print(f"ERROR: diagnostic extraction failed: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    contact_rel = contact_sheet.resolve().relative_to(project).as_posix()
    manifest = {
        "schema_version": 1,
        "project_id": project.name,
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "tool": "tools/make_diagnostics.py",
        "video": video_rel,
        "video_probe": probe,
        "frames": frame_entries,
        "contact_sheet": contact_rel,
        "grid": {"columns": columns, "rows": rows},
        "review_status": "not-reviewed",
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if args.update_report:
        visual = report.setdefault("visual", {})
        if not isinstance(visual, dict):
            print("ERROR: QA report visual section is not an object", file=sys.stderr)
            return 1
        visual["frame_checks"] = [
            {"frame": entry["frame"], "image": entry["image"], "status": "not-reviewed", "notes": ""}
            for entry in frame_entries
        ]
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"Video: {video_rel} ({total_frames} frames at {fps:g} FPS)")
    print(f"Diagnostic frames: {len(frame_entries)} -> {out_dir.resolve().relative_to(project).as_posix()}/")
    print(f"Contact sheet: {contact_rel}")
    print(f"Manifest: {manifest_path.resolve().relative_to(project).as_posix()}")
    if args.update_report:
        print("QA report visual.frame_checks replaced with not-reviewed entries for these frames.")
    else:
        print("No review statuses were changed; inspect the frames and update visual.frame_checks yourself.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
