#!/usr/bin/env python3
"""Inspect, validate and update the animation production task graph.

This tool manages task state only. It does not execute external creative tools.
Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATE = ROOT / "production" / "state.json"
SCHEMA_VERSION = 2
DEPARTMENTS = {
    "Creative", "Asset", "Cinematography", "Animation",
    "Post-production", "QA & Delivery",
}
STATUSES = {"pending", "ready", "in_progress", "blocked", "failed", "completed", "skipped"}
APPROVAL_STATUSES = {"not_required", "pending", "approved", "rejected"}
REQUIRED = {
    "id", "department", "title", "status", "depends_on", "inputs", "outputs",
    "acceptance_criteria", "approval", "evidence", "notes",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_state(path: Path) -> dict:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(
            f"State file not found: {path}. Copy templates/production-state.example.json to production/state.json."
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}")
    if not isinstance(state, dict):
        raise ValueError("State root must be a JSON object.")
    return state


def save_state(path: Path, state: dict) -> None:
    state["updated_at"] = now_utc()
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def safe_relative_path(value: str) -> str | None:
    path = Path(value)
    if not value.strip() or path.is_absolute() or ".." in path.parts:
        return None
    return path.as_posix()


def project_root_for(state_path: Path, override: Path | None) -> Path:
    if override is not None:
        return override.resolve()
    resolved = state_path.resolve()
    if resolved.parent.name == "production":
        return resolved.parent.parent
    return resolved.parent


def validate_approval(task_id: str, approval: object, errors: list[str]) -> None:
    if not isinstance(approval, dict):
        errors.append(f"{task_id}: approval must be an object")
        return
    required = approval.get("required")
    status = approval.get("status")
    if not isinstance(required, bool):
        errors.append(f"{task_id}: approval.required must be a boolean")
    if status not in APPROVAL_STATUSES:
        errors.append(f"{task_id}: approval.status must be one of {sorted(APPROVAL_STATUSES)}")
        return
    if required is False and status != "not_required":
        errors.append(f"{task_id}: approval.status must be 'not_required' when approval.required is false")
    if required is True and status == "not_required":
        errors.append(f"{task_id}: approval.status cannot be 'not_required' when approval.required is true")
    decided_by = approval.get("decided_by")
    decided_at = approval.get("decided_at")
    note = approval.get("note", "")
    if not isinstance(note, str):
        errors.append(f"{task_id}: approval.note must be a string")
    if status in {"approved", "rejected"}:
        if not isinstance(decided_by, str) or not decided_by.strip():
            errors.append(f"{task_id}: approval.decided_by must be a non-empty string when {status}")
        if not isinstance(decided_at, str) or not decided_at.strip():
            errors.append(f"{task_id}: approval.decided_at must be a non-empty string when {status}")
    elif status == "pending":
        if decided_by not in (None, ""):
            errors.append(f"{task_id}: approval.decided_by must be null while pending")
        if decided_at not in (None, ""):
            errors.append(f"{task_id}: approval.decided_at must be null while pending")


def validate_evidence(task_id: str, evidence: object, errors: list[str]) -> None:
    if not isinstance(evidence, list):
        errors.append(f"{task_id}: evidence must be an array")
        return
    for index, item in enumerate(evidence):
        label = f"{task_id}: evidence[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        path = item.get("path")
        if not isinstance(path, str) or safe_relative_path(path) is None:
            errors.append(f"{label}.path must be a safe project-relative path")
        kind = item.get("kind")
        if kind not in {"file", "directory"}:
            errors.append(f"{label}.kind must be 'file' or 'directory'")
        recorded_at = item.get("recorded_at")
        if not isinstance(recorded_at, str) or not recorded_at.strip():
            errors.append(f"{label}.recorded_at must be a non-empty string")
        if "note" in item and not isinstance(item["note"], str):
            errors.append(f"{label}.note must be a string")
        if kind == "file":
            digest = item.get("sha256")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                errors.append(f"{label}.sha256 must be a 64-character lowercase hex digest")
            size = item.get("size")
            if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
                errors.append(f"{label}.size must be a positive integer")
        elif kind == "directory":
            file_count = item.get("file_count")
            if not isinstance(file_count, int) or isinstance(file_count, bool) or file_count <= 0:
                errors.append(f"{label}.file_count must be a positive integer")


def validate(state: dict) -> list[str]:
    errors: list[str] = []
    if state.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if not isinstance(state.get("project_id"), str) or not state["project_id"].strip():
        errors.append("project_id must be a non-empty string")
    if state.get("updated_at") is not None and not isinstance(state.get("updated_at"), str):
        errors.append("updated_at must be null or an ISO timestamp string")
    if not isinstance(state.get("current_stage"), str) or not state["current_stage"].strip():
        errors.append("current_stage must be a non-empty string")
    tasks = state.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return errors + ["tasks must be a non-empty array"]

    by_id: dict[str, dict] = {}
    for index, task in enumerate(tasks):
        label = f"tasks[{index}]"
        if not isinstance(task, dict):
            errors.append(f"{label} must be an object")
            continue
        missing = sorted(REQUIRED - task.keys())
        if missing:
            errors.append(f"{label} missing fields: {', '.join(missing)}")
            continue
        task_id = task["id"]
        if not isinstance(task_id, str) or not task_id.strip():
            errors.append(f"{label}.id must be a non-empty string")
            continue
        if task_id in by_id:
            errors.append(f"duplicate task id: {task_id}")
        by_id[task_id] = task
        if task.get("department") not in DEPARTMENTS:
            errors.append(f"{task_id}: unknown department '{task.get('department')}'")
        if task.get("status") not in STATUSES:
            errors.append(f"{task_id}: invalid status '{task.get('status')}'")
        for field in ("depends_on", "inputs", "outputs", "acceptance_criteria"):
            if not isinstance(task.get(field), list) or any(not isinstance(v, str) or not v.strip() for v in task[field]):
                errors.append(f"{task_id}: {field} must be an array of non-empty strings")
        for output in task.get("outputs", []) if isinstance(task.get("outputs"), list) else []:
            if isinstance(output, str) and safe_relative_path(output) is None:
                errors.append(f"{task_id}: output path must be project-relative: '{output}'")
        if not isinstance(task.get("title"), str) or not task["title"].strip():
            errors.append(f"{task_id}: title must be a non-empty string")
        if not isinstance(task.get("notes"), str):
            errors.append(f"{task_id}: notes must be a string")
        validate_approval(task_id, task.get("approval"), errors)
        validate_evidence(task_id, task.get("evidence"), errors)
        if task.get("status") == "completed":
            if not task.get("acceptance_criteria"):
                errors.append(f"{task_id}: completed task has no acceptance criteria")
            if not task.get("evidence"):
                errors.append(f"{task_id}: completed task has no evidence")
            if not task.get("outputs"):
                errors.append(f"{task_id}: completed task has no outputs")
            approval = task.get("approval")
            if isinstance(approval, dict) and approval.get("required") is True:
                if approval.get("status") != "approved":
                    errors.append(f"{task_id}: completed task requires approval status 'approved'")

    for task_id, task in by_id.items():
        for dep in task.get("depends_on", []):
            if dep == task_id:
                errors.append(f"{task_id}: task cannot depend on itself")
            elif dep not in by_id:
                errors.append(f"{task_id}: unknown dependency '{dep}'")

    # Detect dependency cycles with depth-first traversal.
    graph = {task_id: [d for d in task.get("depends_on", []) if d in by_id] for task_id, task in by_id.items()}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"dependency cycle detected at task '{node}'")
            return
        if node in visited:
            return
        visiting.add(node)
        for dep in graph[node]:
            visit(dep)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)

    for task_id, task in by_id.items():
        if task.get("status") == "completed":
            unfinished = [d for d in task.get("depends_on", []) if d in by_id and by_id[d].get("status") not in {"completed", "skipped"}]
            if unfinished:
                errors.append(f"{task_id}: marked completed while dependencies are unfinished: {', '.join(unfinished)}")
    return errors


def ready_tasks(state: dict) -> list[dict]:
    tasks = state.get("tasks", [])
    by_id = {t["id"]: t for t in tasks if isinstance(t, dict) and isinstance(t.get("id"), str)}
    ready = []
    for task in tasks:
        if not isinstance(task, dict) or task.get("status") != "pending":
            continue
        deps = task.get("depends_on", [])
        if all(dep in by_id and by_id[dep].get("status") in {"completed", "skipped"} for dep in deps):
            ready.append(task)
    return ready


def find_task(state: dict, task_id: str) -> dict:
    for task in state.get("tasks", []):
        if isinstance(task, dict) and task.get("id") == task_id:
            return task
    raise ValueError(f"Unknown task id: {task_id}")


def collect_evidence(project_root: Path, relative: str, note: str = "") -> dict:
    normalized = safe_relative_path(relative)
    if normalized is None:
        raise ValueError(f"Evidence path must be project-relative: {relative}")
    target = (project_root / normalized).resolve()
    try:
        target.relative_to(project_root.resolve())
    except ValueError:
        raise ValueError(f"Evidence path escapes the project root: {relative}")
    if not target.exists():
        raise ValueError(f"Evidence path does not exist: {normalized}")
    entry: dict[str, object] = {"path": normalized, "recorded_at": now_utc(), "note": note}
    if target.is_file():
        data = target.read_bytes()
        if not data:
            raise ValueError(f"Evidence file is empty: {normalized}")
        entry.update({
            "kind": "file",
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    elif target.is_dir():
        files = [p for p in target.rglob("*") if p.is_file()]
        if not files:
            raise ValueError(f"Evidence directory contains no files: {normalized}")
        entry.update({"kind": "directory", "file_count": len(files)})
    else:
        raise ValueError(f"Evidence path is not a regular file or directory: {normalized}")
    return entry


def verify_state(state: dict, project_root: Path) -> list[str]:
    errors: list[str] = []
    for task in state.get("tasks", []):
        if task.get("status") != "completed":
            continue
        task_id = task["id"]
        approval = task.get("approval", {})
        if approval.get("required") and approval.get("status") != "approved":
            errors.append(f"{task_id}: approval is {approval.get('status')!r}, expected 'approved'")
        evidence_paths: set[str] = set()
        for index, item in enumerate(task.get("evidence", [])):
            relative = item.get("path")
            if not isinstance(relative, str) or safe_relative_path(relative) is None:
                errors.append(f"{task_id}: evidence[{index}] has unsafe path")
                continue
            evidence_paths.add(relative)
            target = project_root / relative
            if not target.exists():
                errors.append(f"{task_id}: evidence path is missing: {relative}")
                continue
            if item.get("kind") == "file":
                if not target.is_file():
                    errors.append(f"{task_id}: expected file evidence but found directory: {relative}")
                    continue
                data = target.read_bytes()
                if len(data) != item.get("size"):
                    errors.append(f"{task_id}: evidence size changed for {relative}")
                if hashlib.sha256(data).hexdigest() != item.get("sha256"):
                    errors.append(f"{task_id}: evidence checksum changed for {relative}")
            elif item.get("kind") == "directory":
                if not target.is_dir():
                    errors.append(f"{task_id}: expected directory evidence but found file: {relative}")
                    continue
                file_count = len([p for p in target.rglob("*") if p.is_file()])
                if file_count != item.get("file_count"):
                    errors.append(f"{task_id}: evidence file count changed for {relative}")
        for output in task.get("outputs", []):
            normalized_output = safe_relative_path(output)
            if normalized_output is None:
                errors.append(f"{task_id}: declared output is unsafe: {output}")
                continue
            if normalized_output not in evidence_paths:
                errors.append(f"{task_id}: output has no matching evidence entry: {output}")
            target = project_root / output
            if not target.exists():
                errors.append(f"{task_id}: declared output is missing: {output}")
            elif target.is_dir() and not any(p.is_file() for p in target.rglob("*")):
                errors.append(f"{task_id}: declared output directory is empty: {output}")
    return errors


def format_task_list(tasks: list[dict]) -> list[str]:
    return [f"{task['id']} [{task['department']}] {task['title']}" for task in tasks]


def cmd_complete(state: dict, task: dict, project_root: Path, extra_evidence: list[str], note: str) -> None:
    task_id = task["id"]
    if task["status"] not in {"pending", "ready", "in_progress"}:
        raise ValueError(f"{task_id}: cannot complete a task in status '{task['status']}'")
    if task["status"] == "pending":
        by_id = {t["id"]: t for t in state["tasks"]}
        unfinished = [d for d in task["depends_on"] if d in by_id and by_id[d]["status"] not in {"completed", "skipped"}]
        if unfinished:
            raise ValueError(f"{task_id}: dependencies are unfinished: {', '.join(unfinished)}")
    approval = task["approval"]
    if approval["required"] and approval["status"] != "approved":
        raise ValueError(
            f"{task_id}: approval.status is '{approval['status']}'; run 'approve {task_id} --by <name>' first"
        )
    if not task["outputs"]:
        raise ValueError(f"{task_id}: task declares no outputs")
    if task_id == "qa-delivery" or "production/qa/visual-report.json" in task["outputs"]:
        validator = ROOT / "tools" / "validate_visual_qa.py"
        result = subprocess.run(
            [sys.executable, str(validator), str(project_root)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode != 0:
            detail = (result.stdout + result.stderr).strip().replace("\n", " | ")
            raise ValueError(
                f"{task_id}: QA release gate failed (validate_visual_qa.py exit {result.returncode}): {detail}"
            )
    evidence: list[dict] = []
    for output in task["outputs"]:
        evidence.append(collect_evidence(project_root, output))
    recorded = {item["path"] for item in evidence}
    for relative in extra_evidence:
        normalized = safe_relative_path(relative)
        if normalized is None:
            raise ValueError(f"Evidence path must be project-relative: {relative}")
        if normalized in recorded:
            continue
        evidence.append(collect_evidence(project_root, normalized))
        recorded.add(normalized)
    task["evidence"] = evidence
    task["status"] = "completed"
    if note:
        task["notes"] = f"{task['notes']}\n{note}".strip() if task["notes"] else note


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=("validate", "status", "ready", "start", "approve", "complete", "verify"),
    )
    parser.add_argument("task_id", nargs="?", help="Task id for start, approve and complete")
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--project-root", type=Path, help="Override project root used for artifact checks")
    parser.add_argument("--by", help="Approver name for approve")
    parser.add_argument("--note", default="", help="Note for start, approve or complete")
    parser.add_argument("--reject", action="store_true", help="Record a rejected approval with 'approve'")
    parser.add_argument("--evidence", action="append", default=[], help="Additional evidence path for complete")
    args = parser.parse_args()

    try:
        state = load_state(args.state)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = validate(state)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Validation failed: {len(errors)} error(s)")
        return 1

    tasks = state["tasks"]
    counts = Counter(task["status"] for task in tasks)
    if args.command == "validate":
        print(f"Valid task graph: {len(tasks)} tasks, {len(ready_tasks(state))} ready")
        return 0
    if args.command == "status":
        print(f"Project: {state['project_id']}")
        for status in sorted(STATUSES):
            if counts[status]:
                print(f"  {status}: {counts[status]}")
        print(f"  total: {len(tasks)}")
        return 0
    if args.command == "ready":
        ready = ready_tasks(state)
        if not ready:
            print("No tasks are currently ready.")
        for line in format_task_list(ready):
            print(line)
        return 0
    if args.command == "verify":
        project_root = project_root_for(args.state, args.project_root)
        verify_errors = verify_state(state, project_root)
        if verify_errors:
            for error in verify_errors:
                print(f"ERROR: {error}")
            print(f"Verification failed: {len(verify_errors)} error(s)")
            return 1
        print(f"Verified {counts['completed']} completed task(s) against {project_root}")
        return 0

    if not args.task_id:
        print(f"ERROR: command '{args.command}' requires a task id", file=sys.stderr)
        return 2
    try:
        task = find_task(state, args.task_id)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    project_root = project_root_for(args.state, args.project_root)
    try:
        if args.command == "start":
            if task["status"] != "pending":
                raise ValueError(f"{task['id']}: only pending tasks can be started (status is '{task['status']}')")
            by_id = {t["id"]: t for t in state["tasks"]}
            unfinished = [d for d in task["depends_on"] if d in by_id and by_id[d]["status"] not in {"completed", "skipped"}]
            if unfinished:
                raise ValueError(f"{task['id']}: dependencies are unfinished: {', '.join(unfinished)}")
            task["status"] = "in_progress"
            if args.note:
                task["notes"] = f"{task['notes']}\n{args.note}".strip() if task["notes"] else args.note
            save_state(args.state, state)
            print(f"Started {task['id']}")
        elif args.command == "approve":
            approval = task["approval"]
            if not approval["required"]:
                raise ValueError(f"{task['id']}: task does not require approval")
            if not args.by or not args.by.strip():
                raise ValueError("approve requires --by <name>")
            approval["status"] = "rejected" if args.reject else "approved"
            approval["decided_by"] = args.by.strip()
            approval["decided_at"] = now_utc()
            approval["note"] = args.note
            save_state(args.state, state)
            print(f"Recorded approval '{approval['status']}' for {task['id']} by {approval['decided_by']}")
        elif args.command == "complete":
            cmd_complete(state, task, project_root, args.evidence, args.note)
            save_state(args.state, state)
            print(f"Completed {task['id']} with {len(task['evidence'])} evidence item(s)")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
