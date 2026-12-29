#!/usr/bin/env python3
"""Validate a visual-QA report and optionally probe its rendered video with ffprobe.

The report separates automated checks, technical probe data, human visual review
and explicit not-run items. A successful verdict requires passing automated
checks, completed frame/motion review and a recorded human verdict.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCHEMA_VERSION = 2
VISUAL_STATUSES = {"pass", "fail", "not-reviewed"}
AUTOMATED_CHECK_STATUSES = {"pass", "fail", "not-run"}
AUTOMATED_STATUSES = {"not-run", "passed", "failed", "incomplete"}
AUTOMATED_CHECKS = (
    "media_metadata",
    "format_match",
    "blank_frames",
    "missing_assets",
    "determinism",
)
MOTION_CHECKS = (
    "character_identity",
    "pose_continuity",
    "foot_contact",
    "limb_intersections",
    "camera_continuity",
    "flicker_and_freeze",
    "asset_visibility",
)
VERDICTS = {"not-reviewed", "pass", "pass-with-notes", "revise", "reject"}
SEVERITIES = {"critical", "major", "minor", "observation"}
RETRY_RESULTS = {"passed", "failed", "pending"}
MAX_ATTEMPTS_PER_CHECK = 2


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
    return (
        header.startswith(bytes([137, 80, 78, 71, 13, 10, 26, 10]))
        or header.startswith(bytes([255, 216, 255]))
        or (header[:4] == b"RIFF" and header[8:12] == b"WEBP")
    )


def safe_relative(value: object) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    path = Path(value)
    return not path.is_absolute() and ".." not in path.parts


def probe_video(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is not installed; install FFmpeg or run without --probe")
    result = subprocess.run(
        [
            ffprobe, "-v", "error", "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames",
            "-of", "json", str(path),
        ],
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
    return {
        "probe_tool": "ffprobe",
        "probe_status": "passed",
        "video_codec": video.get("codec_name"),
        "width": video.get("width"),
        "height": video.get("height"),
        "fps": round(fps, 6),
        "duration_seconds": round(duration, 6),
        "frame_count": int(frames) if frames and str(frames).isdigit() else None,
        "audio_stream": audio,
    }


def validate_technical(technical: object, errors: list[str]) -> dict:
    if not isinstance(technical, dict):
        errors.append("technical must be an object")
        return {}
    if technical.get("probe_status") not in {"not-run", "passed", "failed"}:
        errors.append("technical.probe_status must be not-run, passed or failed")
    if technical.get("probe_status") == "passed":
        for field in ("width", "height"):
            value = technical.get(field)
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                errors.append(f"technical.{field} must be a positive integer when probe passed")
        for field in ("fps", "duration_seconds"):
            value = technical.get(field)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
                errors.append(f"technical.{field} must be a positive number when probe passed")
        if not isinstance(technical.get("video_codec"), str) or not technical["video_codec"].strip():
            errors.append("technical.video_codec must be recorded when probe passed")
    return technical


def validate_automated(automated: object, errors: list[str]) -> dict:
    if not isinstance(automated, dict):
        errors.append("automated must be an object")
        return {}
    status = automated.get("status")
    if status not in AUTOMATED_STATUSES:
        errors.append("automated.status must be not-run, passed, failed or incomplete")
    checks = automated.get("checks")
    if not isinstance(checks, dict):
        errors.append("automated.checks must be an object")
        return automated
    values: dict[str, str] = {}
    for key in AUTOMATED_CHECKS:
        value = checks.get(key)
        if value not in AUTOMATED_CHECK_STATUSES:
            errors.append(f"automated.checks.{key} must be pass, fail or not-run")
        else:
            values[key] = value
    extra = sorted(set(checks) - set(AUTOMATED_CHECKS))
    for key in extra:
        if checks[key] not in AUTOMATED_CHECK_STATUSES:
            errors.append(f"automated.checks.{key} must be pass, fail or not-run")
    if status == "passed" and any(values.get(key) != "pass" for key in AUTOMATED_CHECKS):
        errors.append("automated.status 'passed' requires every required automated check to be 'pass'")
    if status == "failed" and not any(values.get(key) == "fail" for key in AUTOMATED_CHECKS):
        errors.append("automated.status 'failed' requires at least one failing automated check")
    if status == "incomplete" and (
        any(values.get(key) == "fail" for key in AUTOMATED_CHECKS)
        or not any(values.get(key) == "not-run" for key in AUTOMATED_CHECKS)
    ):
        errors.append("automated.status 'incomplete' requires not-run checks and no failing checks")
    if status == "not-run" and any(values.get(key) != "not-run" for key in AUTOMATED_CHECKS):
        errors.append("automated.status 'not-run' requires every automated check to be 'not-run'")
    if "tool" in automated and (not isinstance(automated["tool"], str) or not automated["tool"].strip()):
        errors.append("automated.tool must be a non-empty string")
    if "run_at" in automated and automated["run_at"] is not None and not isinstance(automated["run_at"], str):
        errors.append("automated.run_at must be null or a timestamp string")
    if "details" in automated and not isinstance(automated["details"], dict):
        errors.append("automated.details must be an object")
    return automated


def validate_visual(project: Path, visual: object, errors: list[str]) -> dict:
    if not isinstance(visual, dict):
        errors.append("visual must be an object")
        return {}
    frames = visual.get("frame_checks")
    if not isinstance(frames, list) or len(frames) < 3:
        errors.append("visual.frame_checks must contain at least three diagnostic frames")
        frames = frames if isinstance(frames, list) else []
    seen: set[int] = set()
    for index, item in enumerate(frames):
        label = f"visual.frame_checks[{index}]"
        if not isinstance(item, dict) or not isinstance(item.get("frame"), int) or isinstance(item.get("frame"), bool):
            errors.append(f"{label} needs an integer frame number")
            continue
        if item["frame"] < 0 or item["frame"] in seen:
            errors.append(f"invalid or duplicate diagnostic frame: {item['frame']}")
        seen.add(item["frame"])
        if item.get("status") not in VISUAL_STATUSES:
            errors.append(f"frame {item['frame']}: invalid status")
        if not isinstance(item.get("image"), str) or not item["image"].strip():
            errors.append(f"frame {item['frame']}: image evidence path is required")
        elif item.get("status") == "pass":
            evidence = (project / item["image"]).resolve()
            try:
                evidence.relative_to(project.resolve())
            except ValueError:
                errors.append(f"frame {item['frame']}: evidence path escapes project")
            else:
                if not evidence.is_file() or not is_image_file(evidence):
                    errors.append(f"frame {item['frame']}: passed frame evidence must exist inside the project as an image")
        if item.get("status") == "fail" and not str(item.get("notes", "")).strip():
            errors.append(f"frame {item['frame']}: failed frame check requires notes")
    motion = visual.get("motion_checks")
    if not isinstance(motion, dict):
        errors.append("visual.motion_checks object is required")
    else:
        for key in MOTION_CHECKS:
            if motion.get(key) not in VISUAL_STATUSES:
                errors.append(f"motion check {key!r} needs pass/fail/not-reviewed status")
        if "notes" in motion and not isinstance(motion["notes"], str):
            errors.append("visual.motion_checks.notes must be a string")
    findings = visual.get("findings")
    if not isinstance(findings, list):
        errors.append("visual.findings must be a list")
    else:
        for index, finding in enumerate(findings):
            if (
                not isinstance(finding, dict)
                or finding.get("severity") not in SEVERITIES
                or not isinstance(finding.get("description"), str)
                or not finding["description"].strip()
            ):
                errors.append(f"finding {index} needs severity and description")
    return visual


def validate_report(project: Path, report: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(report, dict):
        return ["visual QA report must be a JSON object"]
    if report.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"report schema_version must be {SCHEMA_VERSION}")
    if report.get("project_id") != project.name:
        errors.append("report project_id must match project folder name")
    if not safe_relative(report.get("render_file")):
        errors.append("render_file must be a non-empty project-relative path")

    technical = validate_technical(report.get("technical"), errors)
    automated = validate_automated(report.get("automated"), errors)
    visual = validate_visual(project, report.get("visual"), errors)

    human = report.get("human_review")
    if not isinstance(human, dict):
        errors.append("human_review must be an object")
        human = {}
    else:
        if not isinstance(human.get("target_size"), str) or not human["target_size"].strip():
            errors.append("human_review.target_size is required")
        if not isinstance(human.get("reviewer"), str):
            errors.append("human_review.reviewer must be a string")
        if not isinstance(human.get("date"), str):
            errors.append("human_review.date must be a string")
        if human.get("verdict") not in VERDICTS:
            errors.append("human_review.verdict is invalid")
        if human.get("verdict") != "not-reviewed":
            for field in ("reviewer", "date"):
                if not isinstance(human.get(field), str) or not human[field].strip():
                    errors.append(f"human_review.{field} is required once a verdict is recorded")

    not_run = report.get("not_run")
    if not isinstance(not_run, list):
        errors.append("not_run must be a list")
    else:
        for index, item in enumerate(not_run):
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("check"), str) or not item["check"].strip()
                or not isinstance(item.get("reason"), str) or not item["reason"].strip()
            ):
                errors.append(f"not_run[{index}] needs non-empty check and reason")

    retry_log = report.get("retry_log")
    if not isinstance(retry_log, list):
        errors.append("retry_log must be a list")
    else:
        attempts: dict[str, list[int]] = {}
        for index, item in enumerate(retry_log):
            label = f"retry_log[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{label} must be an object")
                continue
            attempt = item.get("attempt")
            if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
                errors.append(f"{label}.attempt must be a positive integer")
                continue
            check = item.get("check")
            if not isinstance(check, str) or not check.strip():
                errors.append(f"{label}.check must be a non-empty string")
                continue
            if not isinstance(item.get("action"), str) or not item["action"].strip():
                errors.append(f"{label}.action must be a non-empty string")
            if item.get("result") not in RETRY_RESULTS:
                errors.append(f"{label}.result must be passed, failed or pending")
            attempts.setdefault(check, []).append(attempt)
        for check, values in attempts.items():
            if len(values) != len(set(values)):
                errors.append(f"retry_log check {check!r} has duplicate attempt numbers")
            if max(values) > MAX_ATTEMPTS_PER_CHECK:
                errors.append(f"retry_log check {check!r} exceeds the retry bound of {MAX_ATTEMPTS_PER_CHECK} attempts")

    limitations = report.get("limitations")
    if not isinstance(limitations, list) or any(not isinstance(item, str) for item in limitations):
        errors.append("limitations must be a list of strings")

    if human.get("verdict") in {"pass", "pass-with-notes"}:
        render_file = report.get("render_file")
        if safe_relative(render_file):
            render_path = (project / render_file).resolve()
            try:
                render_path.relative_to(project.resolve())
            except ValueError:
                errors.append("approved report render_file escapes project")
            else:
                if not render_path.is_file() or render_path.stat().st_size == 0:
                    errors.append("approved report requires an existing non-empty render_file inside the project")

    # Reference automation results to silence unused warnings for variables used by callers.
    _ = (technical, automated, visual)
    return errors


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

    errors = validate_report(project, report)
    if args.probe and isinstance(report, dict):
        render = args.render or Path(str(report.get("render_file", "renders/final/final-16x9.mp4")))
        render = render if render.is_absolute() else project / render
        try:
            technical = probe_video(render)
            report["technical"] = technical
            if not errors:
                errors = validate_report(project, report)
            print("Technical probe:")
            print(json.dumps(technical, indent=2))
        except (RuntimeError, ValueError, subprocess.CalledProcessError, OSError, json.JSONDecodeError) as exc:
            errors.append(f"video probe failed: {exc}")

    if errors:
        print("Visual QA report validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1

    automated = report["automated"]
    visual = report["visual"]
    human = report["human_review"]
    frames = visual["frame_checks"]
    motion = visual["motion_checks"]
    findings = visual["findings"]
    automated_checks = automated["checks"]
    technical = report["technical"]

    print(
        f"Report structure PASSED: automated={automated.get('status')}, "
        f"{len(frames)} frame review(s), {len(findings)} finding(s), human verdict={human.get('verdict')}."
    )

    failed_reasons: list[str] = []
    if human.get("verdict") in {"revise", "reject"}:
        failed_reasons.append(f"human verdict is {human['verdict']}")
    if any(item["status"] == "fail" for item in frames):
        failed_reasons.append("one or more frame checks failed")
    if any(motion[key] == "fail" for key in MOTION_CHECKS):
        failed_reasons.append("one or more motion checks failed")
    if any(f.get("severity") in {"critical", "major"} for f in findings):
        failed_reasons.append("critical/major findings remain open")
    if automated.get("status") == "failed" or any(
        automated_checks[key] == "fail" for key in AUTOMATED_CHECKS
    ):
        failed_reasons.append("automated checks failed")
    if technical.get("probe_status") == "failed":
        failed_reasons.append("technical probe failed")
    if failed_reasons:
        print("QA verdict: NOT APPROVED. " + "; ".join(failed_reasons) + ".")
        return 1

    incomplete_reasons: list[str] = []
    if human.get("verdict") == "not-reviewed":
        incomplete_reasons.append("human review verdict is not recorded")
    if any(item["status"] == "not-reviewed" for item in frames):
        incomplete_reasons.append("frame checks remain unreviewed")
    if any(motion[key] == "not-reviewed" for key in MOTION_CHECKS):
        incomplete_reasons.append("motion checks remain unreviewed")
    if automated.get("status") != "passed" or any(
        automated_checks[key] != "pass" for key in AUTOMATED_CHECKS
    ):
        incomplete_reasons.append("automated checks are incomplete or not run")
    if technical.get("probe_status") != "passed":
        incomplete_reasons.append("technical probe has not passed")
    if incomplete_reasons:
        print("QA is INCOMPLETE: " + "; ".join(incomplete_reasons) + ".")
        return 2

    print("QA verdict: APPROVED by recorded automated checks and recorded human review.")
    print("This tool validates recorded evidence; it does not perform human visual inspection.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
