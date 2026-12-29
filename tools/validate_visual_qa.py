#!/usr/bin/env python3
"""Validate a visual-QA report and optionally probe its rendered video with ffprobe."""\n# A successful verdict requires recorded frame evidence and completed motion review.
from __future__ import annotations
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

STATUSES = {"pass", "fail", "not-reviewed"}
MOTION_CHECKS = ("character_identity", "pose_continuity", "foot_contact", "limb_intersections", "camera_continuity", "flicker_and_freeze", "asset_visibility")

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON {path}: {exc}") from exc

def is_image_file(path: Path) -> bool:
    try:
        header = path.read_bytes()[:12]
    except OSError:
        return False
    return header.startswith(bytes([137,80,78,71,13,10,26,10])) or header.startswith(bytes([255,216,255])) or (header[:4] == b"RIFF" and header[8:12] == b"WEBP")

def probe_video(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is not installed; install FFmpeg or run without --probe")
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames", "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    data = json.loads(result.stdout)
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not video:
        raise ValueError("render has no video stream")
    audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    rate = video.get("r_frame_rate", "0/1").split("/")
    fps = float(rate[0]) / float(rate[1]) if len(rate) == 2 and float(rate[1]) else 0
    duration = float(data.get("format", {}).get("duration", 0))
    frames = video.get("nb_frames")
    return {"probe_tool":"ffprobe","probe_status":"passed","video_codec":video.get("codec_name"),"width":video.get("width"),"height":video.get("height"),"fps":round(fps,6),"duration_seconds":round(duration,6),"frame_count":int(frames) if frames and str(frames).isdigit() else None,"audio_stream":audio}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project root")
    parser.add_argument("--report", type=Path, default=Path("production/qa/visual-report.json"))
    parser.add_argument("--probe", action="store_true", help="Probe the render with ffprobe")
    parser.add_argument("--render", type=Path, help="Render path, relative to project root unless absolute")
    args = parser.parse_args()
    project = args.project.resolve()
    report_path = args.report if args.report.is_absolute() else project / args.report
    try:
        report = load_json(report_path)
    except ValueError as exc:
        print(f"Visual QA FAILED: {exc}", file=sys.stderr)
        return 1
    errors = []
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        errors.append("report schema_version must be 1")
    if report.get("project_id") != project.name:
        errors.append("report project_id must match project folder name")
    review = report.get("review", {})
    if not isinstance(review, dict) or not review.get("reviewer") or not review.get("date"):
        errors.append("reviewer and review date are required")
    if review.get("verdict") not in {"not-reviewed","pass","pass-with-notes","revise","reject"}:
        errors.append("review verdict is invalid")
    frames = report.get("frame_checks")
    if not isinstance(frames, list) or not frames:
        errors.append("at least one diagnostic frame review is required")
    else:
        seen = set()
        for item in frames:
            if not isinstance(item, dict) or not isinstance(item.get("frame"), int):
                errors.append("each frame check needs an integer frame number")
                continue
            if item["frame"] < 0 or item["frame"] in seen:
                errors.append(f"invalid or duplicate diagnostic frame: {item['frame']}")
            seen.add(item["frame"])
            if item.get("status") not in STATUSES:
                errors.append(f"frame {item['frame']}: invalid status")
            if not item.get("image"):
                errors.append(f"frame {item['frame']}: image evidence path is required")
            elif item.get("status") == "pass":
                evidence = (project / item["image"]).resolve()
                if not evidence.is_relative_to(project) or not evidence.is_file() or not is_image_file(evidence):
                    errors.append(f"frame {item['frame']}: passed frame evidence must exist inside the project")
    motion = report.get("motion_checks")
    if not isinstance(motion, dict):
        errors.append("motion_checks object is required")
    else:
        for key in MOTION_CHECKS:
            if motion.get(key) not in STATUSES:
                errors.append(f"motion check {key!r} needs pass/fail/not-reviewed status")
    findings = report.get("findings")
    if not isinstance(findings, list):
        errors.append("findings must be a list")
    else:
        for index, finding in enumerate(findings):
            if not isinstance(finding, dict) or finding.get("severity") not in {"critical","major","minor","observation"} or not finding.get("description"):
                errors.append(f"finding {index} needs severity and description")
    if args.probe:
        render = args.render or Path(report.get("render_file", "renders/preview/diagnostic.mp4"))
        render = render if render.is_absolute() else project / render
        try:
            technical = probe_video(render)
            report["technical"] = technical
            print("Technical probe:")
            print(json.dumps(technical, indent=2))
        except (RuntimeError, ValueError, subprocess.CalledProcessError, OSError, json.JSONDecodeError) as exc:
            errors.append(f"video probe failed: {exc}")
    if errors:
        print("Visual QA report validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    statuses = [item["status"] for item in frames]
    motion_statuses = [motion[key] for key in MOTION_CHECKS]
    print(f"Report structure PASSED: {len(frames)} frame review(s), {len(findings)} finding(s).")
    if "not-reviewed" in statuses or "not-reviewed" in motion_statuses or review.get("verdict") == "not-reviewed":
        print("QA is INCOMPLETE: one or more visual checks remain unreviewed.")
        return 2
    if any(item["status"] == "fail" for item in frames) or "fail" in motion_statuses or review["verdict"] in {"revise","reject"}:
        print("QA verdict: NOT APPROVED. Resolve findings and rerun review.")
        return 1
    if any(f.get("severity") in {"critical","major"} for f in findings):
        print("QA verdict: NOT APPROVED. Critical/major findings remain open.")
        return 1
    print("QA verdict: APPROVED by the recorded review. This tool does not perform visual inspection.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
