#!/usr/bin/env python3
"""Run objective final-render QA checks and record them in the visual QA report.

Uses standard-library Python plus FFmpeg/ffprobe when available. Checks decoded
frame metadata, configured format coverage, near-blank frames, referenced asset
files and optional repeat-render decoded-frame determinism. It does not replace
human visual review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_visual_qa import probe_video  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FORMAT_DIMENSIONS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
FORMAT_TAGS = {"16:9": "16x9", "9:16": "9x16", "1:1": "1x1"}
REQUIRED_CHECKS = ("media_metadata", "format_match", "blank_frames", "missing_assets", "determinism")
FPS_TOLERANCE = 0.01
DURATION_TOLERANCE = 0.25
BLANK_RANGE_THRESHOLD = 8
BLANK_MAX_THRESHOLD = 8


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_inside(project: Path, raw: str | Path, label: str) -> tuple[Path, str]:
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = project / candidate
    resolved = candidate.resolve()
    try:
        relative = resolved.relative_to(project.resolve()).as_posix()
    except ValueError as exc:
        raise ValueError(f"{label} must be inside the project: {raw}") from exc
    return resolved, relative


def default_renders(config: dict) -> list[str]:
    video = config.get("video", {})
    formats = video.get("output_formats") or ["16:9"]
    fps = video.get("fps", 30)
    suffix = "-60fps" if fps == 60 else ""
    return [f"renders/final/final-{FORMAT_TAGS[str(fmt)]}{suffix}.mp4" for fmt in formats]


def safe_join(project: Path, raw: object) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    candidate = (project / raw).resolve()
    try:
        candidate.relative_to(project.resolve())
    except ValueError:
        return None
    return candidate


def find_missing_assets(project: Path) -> tuple[bool, dict]:
    details: dict[str, object] = {"checked_files": [], "missing": [], "errors": []}
    missing: list[str] = details["missing"]  # type: ignore[assignment]
    errors: list[str] = details["errors"]  # type: ignore[assignment]
    checked: list[str] = details["checked_files"]  # type: ignore[assignment]

    manifest_path = project / "production" / "asset-manifest.json"
    if not manifest_path.is_file():
        missing.append("production/asset-manifest.json")
    else:
        try:
            manifest = load_json(manifest_path)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"asset manifest unreadable: {exc}")
            manifest = None
        if isinstance(manifest, dict) and isinstance(manifest.get("assets"), list):
            for index, entry in enumerate(manifest["assets"]):
                if not isinstance(entry, dict):
                    errors.append(f"asset-manifest entry {index} is not an object")
                    continue
                exported = entry.get("exported_file")
                path = safe_join(project, exported)
                if path is None:
                    missing.append(f"asset[{index}].exported_file {exported!r}")
                else:
                    checked.append(str(exported))
                    if not path.is_file():
                        missing.append(str(exported))
                source = entry.get("source_file")
                if source is not None:
                    source_path = safe_join(project, source)
                    if source_path is None:
                        missing.append(f"asset[{index}].source_file {source!r}")
                    else:
                        checked.append(str(source))
                        if not source_path.is_file():
                            missing.append(str(source))
        elif isinstance(manifest, dict):
            errors.append("asset-manifest.json has no assets list")

    registry_path = project / "production" / "character-registry.json"
    if not registry_path.is_file():
        missing.append("production/character-registry.json")
    else:
        try:
            registry = load_json(registry_path)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"character registry unreadable: {exc}")
            registry = None
        if isinstance(registry, dict) and isinstance(registry.get("characters"), list):
            for index, entry in enumerate(registry["characters"]):
                if not isinstance(entry, dict):
                    errors.append(f"character-registry entry {index} is not an object")
                    continue
                definition = safe_join(project, entry.get("definition"))
                if definition is None or not definition.is_file():
                    missing.append(str(entry.get("definition")))
                    continue
                checked.append(str(entry.get("definition")))
                try:
                    data = load_json(definition)
                except (OSError, json.JSONDecodeError) as exc:
                    errors.append(f"character definition unreadable: {exc}")
                    continue
                asset_files = data.get("asset_files", {}) if isinstance(data, dict) else {}
                if not isinstance(asset_files, dict):
                    continue
                refs: list[object] = []
                if asset_files.get("source") is not None:
                    refs.append(asset_files["source"])
                for key in ("exports", "references"):
                    values = asset_files.get(key, [])
                    if isinstance(values, list):
                        refs.extend(values)
                for raw in refs:
                    path = safe_join(project, raw)
                    if path is None:
                        missing.append(f"character {index} reference {raw!r}")
                    else:
                        checked.append(str(raw))
                        if not path.is_file():
                            missing.append(str(raw))
        elif isinstance(registry, dict):
            errors.append("character-registry.json has no characters list")

    passed = not missing and not errors
    details["passed"] = passed
    return passed, details


def frame_stats(ffmpeg: str, video: Path) -> list[tuple[int, int, int]]:
    """Return (min, max, mean) grayscale values for frames sampled at 2 FPS."""
    result = subprocess.run(
        [
            ffmpeg, "-v", "error", "-i", str(video),
            "-vf", "fps=2,scale=64:36:flags=bilinear,format=gray",
            "-f", "rawvideo", "-",
        ],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip()[-400:] or "ffmpeg decode failed")
    frame_size = 64 * 36
    data = result.stdout
    if not data or len(data) % frame_size:
        raise RuntimeError(f"unexpected decoded frame byte count: {len(data)}")
    stats: list[tuple[int, int, int]] = []
    for offset in range(0, len(data), frame_size):
        chunk = data[offset:offset + frame_size]
        stats.append((min(chunk), max(chunk), sum(chunk) // len(chunk)))
    return stats


def decoded_frame_signature(ffmpeg: str, video: Path) -> list[str]:
    result = subprocess.run(
        [
            ffmpeg, "-v", "error", "-i", str(video),
            "-vf", "fps=2,scale=64:36:flags=bilinear,format=gray",
            "-f", "framemd5", "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[-400:] or "ffmpeg framemd5 failed")
    hashes = []
    for line in result.stdout.splitlines():
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split(",")]
        hashes.append(parts[-1])
    if not hashes:
        raise RuntimeError("no frames decoded")
    return hashes


def tool_version(binary: str) -> str | None:
    if not binary:
        return None
    try:
        result = subprocess.run([binary, "-version"], capture_output=True, text=True, check=False)
    except OSError:
        return None
    first = (result.stdout or result.stderr).strip().splitlines()
    return first[0] if first else None


def update_report(project: Path, report: dict, checks: dict, details: dict, relative_renders: list[str]) -> None:
    statuses = {key: checks[key] for key in REQUIRED_CHECKS}
    if any(value == "fail" for value in statuses.values()):
        overall = "failed"
    elif any(value == "not-run" for value in statuses.values()):
        overall = "incomplete"
    else:
        overall = "passed"

    first_probe = None
    for item in details.get("media_metadata", {}).get("renders", []):
        if item.get("probe"):
            first_probe = item["probe"]
            break
    if first_probe:
        report["technical"] = first_probe
    else:
        report["technical"] = {
            "probe_tool": "ffprobe",
            "probe_status": "not-run" if checks["media_metadata"] == "not-run" else "failed",
            "video_codec": None, "width": None, "height": None, "fps": None,
            "duration_seconds": None, "frame_count": None, "audio_stream": None,
        }
    if relative_renders:
        report["render_file"] = relative_renders[0]
    report["automated"] = {
        "status": overall,
        "tool": "tools/qa_checks.py",
        "run_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "checks": statuses,
        "details": details,
    }
    existing_not_run = [
        item for item in report.get("not_run", [])
        if not (isinstance(item, dict) and str(item.get("check", "")).startswith("automated."))
    ]
    for key in REQUIRED_CHECKS:
        if checks[key] == "not-run":
            reason = details.get(key, {}).get("reason", "check was not run")
            existing_not_run.append({"check": f"automated.{key}", "reason": reason})
    report["not_run"] = existing_not_run


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project root")
    parser.add_argument("--report", type=Path, default=Path("production/qa/visual-report.json"))
    parser.add_argument("--render", action="append", default=[], help="Final render path (repeat for each configured format)")
    parser.add_argument("--repeat-render", action="append", default=[], help="Second render of the same composition/settings for determinism comparison")
    args = parser.parse_args()
    project = args.project.resolve()
    if not project.is_dir():
        print(f"ERROR: project folder not found: {project}", file=sys.stderr)
        return 1
    report_path = args.report if args.report.is_absolute() else project / args.report
    try:
        config = load_json(project / "project.config.json")
        report = load_json(report_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read project config or QA report: {exc}", file=sys.stderr)
        return 1
    if not isinstance(config, dict) or not isinstance(report, dict):
        print("ERROR: project.config.json and the QA report must be JSON objects", file=sys.stderr)
        return 1
    if report.get("schema_version") != 2 or report.get("project_id") != project.name:
        print("ERROR: QA report must be schema_version 2 and match the project folder name", file=sys.stderr)
        return 1

    video = config.get("video", {})
    formats = video.get("output_formats") or ["16:9"]
    unknown_formats = [fmt for fmt in formats if fmt not in FORMAT_DIMENSIONS]
    if unknown_formats:
        print(f"ERROR: unsupported configured format(s): {', '.join(map(str, unknown_formats))}", file=sys.stderr)
        return 1
    expected_fps = float(video.get("fps", 30))
    expected_duration = float(video.get("duration_seconds", 0))

    raw_renders = args.render or default_renders(config)
    try:
        resolved_renders = [resolve_inside(project, raw, "render") for raw in raw_renders]
        resolved_repeats = [resolve_inside(project, raw, "repeat render") for raw in args.repeat_render]
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    relative_renders = [relative for _, relative in resolved_renders]

    ffprobe_bin = shutil.which("ffprobe")
    ffmpeg_bin = shutil.which("ffmpeg")
    checks: dict[str, str] = {}
    details: dict[str, dict] = {}

    probe_entries: list[dict] = []
    missing_renders: list[str] = []
    probe_errors: list[str] = []
    for path, relative in resolved_renders:
        entry: dict[str, object] = {"path": relative, "exists": path.is_file(), "probe": None}
        if not path.is_file() or path.stat().st_size == 0:
            missing_renders.append(relative)
            probe_entries.append(entry)
            continue
        if not ffprobe_bin:
            probe_entries.append(entry)
            continue
        try:
            probe = probe_video(path)
            entry["probe"] = probe
        except (RuntimeError, ValueError, subprocess.CalledProcessError, OSError, json.JSONDecodeError) as exc:
            entry["error"] = str(exc)
            probe_errors.append(f"{relative}: {exc}")
        probe_entries.append(entry)

    if not ffprobe_bin:
        checks["media_metadata"] = "not-run"
        details["media_metadata"] = {"reason": "ffprobe is not installed", "renders": probe_entries, "missing": missing_renders}
        checks["format_match"] = "not-run"
        details["format_match"] = {"reason": "ffprobe is required for format checks"}
    elif missing_renders or probe_errors:
        checks["media_metadata"] = "fail"
        details["media_metadata"] = {"renders": probe_entries, "missing": missing_renders, "errors": probe_errors}
        checks["format_match"] = "fail"
        details["format_match"] = {"missing_renders": missing_renders, "errors": probe_errors}
    else:
        checks["media_metadata"] = "pass"
        details["media_metadata"] = {"renders": probe_entries, "missing": []}
        coverage: dict[str, bool] = {fmt: False for fmt in formats}
        mismatches: list[str] = []
        for entry in probe_entries:
            probe = entry["probe"]
            relative = entry["path"]
            dims = (probe["width"], probe["height"])
            matched = [fmt for fmt in formats if dims == FORMAT_DIMENSIONS[fmt]]
            if not matched:
                mismatches.append(f"{relative}: resolution {dims[0]}x{dims[1]} does not match a configured format")
            else:
                for fmt in matched:
                    coverage[fmt] = True
            if abs(float(probe["fps"]) - expected_fps) > FPS_TOLERANCE:
                mismatches.append(f"{relative}: FPS {probe['fps']} != configured {expected_fps:g}")
            if expected_duration > 0 and abs(float(probe["duration_seconds"]) - expected_duration) > DURATION_TOLERANCE:
                mismatches.append(
                    f"{relative}: duration {probe['duration_seconds']}s != configured {expected_duration:g}s"
                    f" (±{DURATION_TOLERANCE:g}s)"
                )
        for fmt, covered in coverage.items():
            if not covered:
                mismatches.append(f"missing render for configured format {fmt} ({FORMAT_DIMENSIONS[fmt][0]}x{FORMAT_DIMENSIONS[fmt][1]})")
        if not resolved_renders:
            mismatches.append("no render files were provided or discovered")
        checks["format_match"] = "fail" if mismatches else "pass"
        details["format_match"] = {
            "expected": {"formats": {fmt: list(FORMAT_DIMENSIONS[fmt]) for fmt in formats}, "fps": expected_fps, "duration_seconds": expected_duration},
            "coverage": coverage,
            "mismatches": mismatches,
        }

    existing_renders = [(path, relative) for path, relative in resolved_renders if path.is_file()]
    if not ffmpeg_bin:
        checks["blank_frames"] = "not-run"
        details["blank_frames"] = {"reason": "ffmpeg is not installed"}
        checks["determinism"] = "not-run"
        details["determinism"] = {"reason": "ffmpeg is not installed"}
    else:
        if not existing_renders:
            checks["blank_frames"] = "fail"
            details["blank_frames"] = {"errors": ["no readable render files to inspect"]}
        else:
            blank_results: dict[str, dict] = {}
            blank_errors: list[str] = []
            for path, relative in existing_renders:
                try:
                    stats = frame_stats(ffmpeg_bin, path)
                except RuntimeError as exc:
                    blank_errors.append(f"{relative}: {exc}")
                    continue
                blanks = [
                    index for index, (low, high, _mean) in enumerate(stats)
                    if (high - low) <= BLANK_RANGE_THRESHOLD or high <= BLANK_MAX_THRESHOLD
                ]
                blank_results[relative] = {
                    "frames_sampled": len(stats),
                    "blank_samples": blanks[:20],
                    "blank_count": len(blanks),
                    "blank_ratio": round(len(blanks) / max(1, len(stats)), 4),
                    "min_range": min(high - low for low, high, _ in stats),
                    "min_max_luma": min(high for _, high, _ in stats),
                }
            failed = bool(blank_errors) or any(
                item["blank_ratio"] >= 0.9 for item in blank_results.values()
            )
            checks["blank_frames"] = "fail" if failed else "pass"
            details["blank_frames"] = {"renders": blank_results, "errors": blank_errors}

        if not resolved_repeats:
            checks["determinism"] = "not-run"
            details["determinism"] = {
                "reason": "supply --repeat-render with a second render of the same composition and settings",
                "pairs": [],
            }
        elif len(resolved_repeats) not in {1, len(resolved_renders)}:
            checks["determinism"] = "fail"
            details["determinism"] = {
                "reason": "--repeat-render count must be 1 or match the --render count",
                "pairs": [],
            }
        else:
            pairs = list(zip(resolved_renders, resolved_repeats)) if len(resolved_repeats) == len(resolved_renders) else [(resolved_renders[0], resolved_repeats[0])]
            pair_results: list[dict] = []
            determinism_errors: list[str] = []
            for (render_path, render_rel), (repeat_path, repeat_rel) in pairs:
                if not render_path.is_file() or not repeat_path.is_file():
                    determinism_errors.append(f"{render_rel} vs {repeat_rel}: render file missing")
                    continue
                try:
                    first = decoded_frame_signature(ffmpeg_bin, render_path)
                    second = decoded_frame_signature(ffmpeg_bin, repeat_path)
                except RuntimeError as exc:
                    determinism_errors.append(f"{render_rel} vs {repeat_rel}: {exc}")
                    continue
                matches = first == second
                pair_results.append({
                    "render": render_rel,
                    "repeat_render": repeat_rel,
                    "frames_compared": len(first),
                    "match": matches,
                    "signature": hashlib.sha256("".join(first).encode("ascii")).hexdigest(),
                })
                if not matches:
                    determinism_errors.append(f"{render_rel} vs {repeat_rel}: decoded frames differ")
            checks["determinism"] = "fail" if determinism_errors else "pass"
            details["determinism"] = {"pairs": pair_results, "errors": determinism_errors}

    assets_ok, assets_details = find_missing_assets(project)
    checks["missing_assets"] = "pass" if assets_ok else "fail"
    details["missing_assets"] = assets_details

    update_report(project, report, checks, details, relative_renders)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"Environment: ffmpeg={tool_version(ffmpeg_bin or '') or 'missing'} | ffprobe={ffprobe_bin or 'missing'}")
    for key in REQUIRED_CHECKS:
        print(f"  {key}: {checks[key]}")
    overall = report["automated"]["status"]
    print(f"Automated QA status: {overall}. Report updated: {report_path}")
    if overall == "passed":
        return 0
    if overall == "incomplete":
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
