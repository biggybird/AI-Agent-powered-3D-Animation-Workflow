#!/usr/bin/env python3
"""Preflight check for the animation workflow repository and project workspaces.

Reports repository integrity, pinned runtime dependencies, required skills,
external tool availability and optional project state. Uses only the Python
standard library.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import production_orchestrator as orchestrator  # noqa: E402

REQUIRED_SKILLS = (
    "sculta",
    "shot-director",
    "shot-direction",
    "3d-cartoon-video-workflow",
    "threejs-remotion-bridge",
    "gsap-core",
    "gsap-timeline",
    "remotion-best-practices",
)
REQUIRED_RUNTIME_DEPS = (
    "three",
    "gsap",
    "@remotion/cli",
    "@remotion/three",
    "remotion",
    "react",
    "react-dom",
    "@react-three/fiber",
)
EXACT_PIN_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


class Report:
    def __init__(self) -> None:
        self.rows: list[dict[str, str]] = []
        self.errors = 0
        self.warnings = 0

    def add(self, status: str, area: str, name: str, detail: str) -> None:
        if status == "ERROR":
            self.errors += 1
        elif status == "WARN":
            self.warnings += 1
        self.rows.append({"status": status, "area": area, "name": name, "detail": detail})
        print(f"{status:5} {area:8} {name}: {detail}")


def run_version(command: list[str], timeout: int = 15) -> str | None:
    try:
        result = subprocess.run(
            command, check=False, capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    output = (result.stdout or result.stderr).strip().splitlines()
    return output[0].strip() if output else ""


def check_python(report: Report) -> None:
    version = sys.version_info
    text = platform.python_version()
    if version >= (3, 10):
        report.add("OK", "runtime", "python", text)
    else:
        report.add("ERROR", "runtime", "python", f"{text} (requires 3.10+)")


def check_repo(report: Report) -> None:
    required_paths = [
        "instructions.md",
        "README.md",
        "templates/runtime/package.json",
        "templates/runtime/package-lock.json",
        "templates/production-state.example.json",
        "templates/production-state.schema.json",
        "templates/visual-qa-report.example.json",
        "tools/production_orchestrator.py",
        "tools/validate_visual_qa.py",
        "tools/qa_checks.py",
        "tools/make_diagnostics.py",
    ]
    missing = [path for path in required_paths if not (ROOT / path).exists()]
    if missing:
        report.add("ERROR", "repo", "required files", "missing: " + ", ".join(missing))
    else:
        report.add("OK", "repo", "required files", f"{len(required_paths)} present")

    missing_skills = [
        skill for skill in REQUIRED_SKILLS
        if not (ROOT / ".agents" / "skills" / skill / "SKILL.md").is_file()
    ]
    if missing_skills:
        report.add("ERROR", "repo", "required skills", "missing: " + ", ".join(missing_skills))
    else:
        report.add("OK", "repo", "required skills", f"{len(REQUIRED_SKILLS)} present")

    skill_dirs = [p for p in (ROOT / ".agents" / "skills").glob("*/SKILL.md")] if (ROOT / ".agents" / "skills").is_dir() else []
    if skill_dirs:
        report.add("OK", "repo", "skill packages", f"{len(skill_dirs)} SKILL.md files")
    else:
        report.add("ERROR", "repo", "skill packages", "no skill packages found")


def check_runtime_pins(report: Report) -> None:
    package_path = ROOT / "templates" / "runtime" / "package.json"
    lock_path = ROOT / "templates" / "runtime" / "package-lock.json"
    if not package_path.is_file() or not lock_path.is_file():
        report.add("ERROR", "runtime", "npm templates", "templates/runtime/package.json or package-lock.json is missing")
        return
    try:
        package = json.loads(package_path.read_text(encoding="utf-8"))
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.add("ERROR", "runtime", "npm templates", f"cannot parse runtime templates: {exc}")
        return
    deps = package.get("dependencies", {})
    unpinned = [name for name in REQUIRED_RUNTIME_DEPS if not EXACT_PIN_RE.fullmatch(str(deps.get(name, "")))]
    if unpinned:
        report.add("ERROR", "runtime", "pinned dependencies", "not pinned exactly: " + ", ".join(unpinned))
    else:
        report.add("OK", "runtime", "pinned dependencies", "three, gsap, remotion, react, r3f pinned exactly")
    lock_root = lock.get("packages", {}).get("", {})
    lock_deps = {**lock_root.get("dependencies", {}), **lock_root.get("devDependencies", {})}
    mismatches = [
        name for name in REQUIRED_RUNTIME_DEPS
        if name in deps and lock_deps.get(name) != deps.get(name)
    ]
    if mismatches:
        report.add("ERROR", "runtime", "lockfile sync", "package-lock.json differs from package.json: " + ", ".join(mismatches))
    else:
        report.add("OK", "runtime", "lockfile sync", "lockfile root matches pinned dependencies")


def external_tool(report: Report, name: str, command: list[str], install_hint: str, env_var: str | None = None) -> None:
    binary = shutil.which(name)
    if env_var and os.environ.get(env_var):
        candidate = Path(os.environ[env_var]).expanduser()
        if candidate.exists():
            binary = str(candidate)
    if binary:
        version = run_version(command) or "version unknown"
        report.add("OK", "tools", name, f"{version} ({binary})")
    else:
        report.add("WARN", "tools", name, f"not found; {install_hint}")


def check_external(report: Report) -> None:
    external_tool(report, "node", ["node", "--version"], "install Node.js for Remotion rendering")
    external_tool(report, "npm", ["npm", "--version"], "install npm for project dependencies")
    external_tool(report, "ffmpeg", ["ffmpeg", "-version"], "install FFmpeg for media verification")
    external_tool(report, "ffprobe", ["ffprobe", "-version"], "install FFmpeg/ffprobe for MP4 checks")
    external_tool(
        report,
        "sculta",
        ["sculta", "--version"],
        "verify the Sculta executable or MCP server separately before asset creation",
        env_var="SCULTA_BIN",
    )


def check_project(report: Report, project: Path) -> None:
    project = project.resolve()
    config_path = project / "project.config.json"
    if not config_path.is_file():
        report.add("ERROR", "project", "config", f"missing {config_path}")
    else:
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            report.add("ERROR", "project", "config", f"invalid JSON: {exc}")
        else:
            video = config.get("video", {})
            formats = video.get("output_formats")
            if not isinstance(formats, list) or not formats or not set(formats).issubset({"16:9", "9:16", "1:1"}):
                report.add("ERROR", "project", "config", "video.output_formats must be a non-empty subset of 16:9, 9:16, 1:1")
            else:
                report.add("OK", "project", "config", f"{config.get('project', {}).get('name', 'unnamed')} ({', '.join(formats)})")

    state_path = project / "production" / "state.json"
    if not state_path.is_file():
        report.add("ERROR", "project", "state", f"missing {state_path}")
    else:
        try:
            state = orchestrator.load_state(state_path)
        except ValueError as exc:
            report.add("ERROR", "project", "state", str(exc))
        else:
            errors = orchestrator.validate(state)
            if errors:
                report.add("ERROR", "project", "state", f"{len(errors)} validation error(s): {errors[0]}")
            else:
                verify_errors = orchestrator.verify_state(state, project)
                if verify_errors:
                    report.add("ERROR", "project", "state", f"{len(verify_errors)} evidence error(s): {verify_errors[0]}")
                else:
                    done = sum(1 for t in state["tasks"] if t.get("status") == "completed")
                    report.add("OK", "project", "state", f"valid; {done} completed task(s) verified")

    for rel in ("production/brief.md", "production/tool-inventory.md", "production/assumptions.md"):
        path = project / rel
        if not path.is_file() or not path.read_text(encoding="utf-8", errors="replace").strip():
            report.add("WARN", "project", rel, "missing or empty")
        else:
            report.add("OK", "project", rel, "present")

    if not (project / "node_modules").is_dir():
        report.add("WARN", "project", "node_modules", "not installed; run 'npm ci' after approving installation")


def render_markdown(report: Report, project: Path | None) -> str:
    lines = [
        "# Tool inventory",
        "",
        f"Generated by `tools/preflight.py` at {orchestrator.now_utc()}.",
        "",
        f"- Repository: `{ROOT}`",
    ]
    if project is not None:
        lines.append(f"- Project: `{project.resolve()}`")
    lines += [
        f"- Errors: {report.errors}",
        f"- Warnings: {report.warnings}",
        "",
        "| Status | Area | Check | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for row in report.rows:
        detail = row["detail"].replace("|", "\\|")
        lines.append(f"| {row['status']} | {row['area']} | {row['name']} | {detail} |")
    lines += [
        "",
        "Warnings describe environment dependencies that must be verified before production;",
        "a passing preflight does not prove rendering or asset export works.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Also inspect a generated project workspace")
    parser.add_argument("--report", type=Path, help="Write a Markdown tool inventory to this path")
    parser.add_argument("--json", dest="json_path", type=Path, help="Write a JSON report to this path")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--skip-external", action="store_true", help="Skip Node/FFmpeg/Sculta external checks")
    args = parser.parse_args()

    report = Report()
    check_python(report)
    check_repo(report)
    check_runtime_pins(report)
    if not args.skip_external:
        check_external(report)
    if args.project is not None:
        check_project(report, args.project)

    print("\nPreflight summary")
    print(f"  Errors: {report.errors}")
    print(f"  Warnings: {report.warnings}")
    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(render_markdown(report, args.project), encoding="utf-8")
        print(f"  Report: {args.report}")
    if args.json_path is not None:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(
            json.dumps({"errors": report.errors, "warnings": report.warnings, "checks": report.rows}, indent=2) + "\n",
            encoding="utf-8",
        )
    if report.errors or (args.strict and report.warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
