#!/usr/bin/env python3
"""Inspect and validate the animation production task graph.

This tool manages task state only. It does not execute external creative tools.
Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATE = ROOT / "production" / "state.json"
DEPARTMENTS = {
    "Creative", "Asset", "Cinematography", "Animation",
    "Post-production", "QA & Delivery",
}
STATUSES = {"pending", "ready", "in_progress", "blocked", "failed", "completed", "skipped"}
REQUIRED = {"id", "department", "title", "status", "depends_on", "inputs", "outputs", "acceptance_criteria", "notes"}


def load_state(path: Path) -> dict:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"State file not found: {path}. Copy templates/production-state.example.json to production/state.json.")
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}")
    if not isinstance(state, dict):
        raise ValueError("State root must be a JSON object.")
    return state


def validate(state: dict) -> list[str]:
    errors: list[str] = []
    if state.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if not isinstance(state.get("project_id"), str) or not state["project_id"].strip():
        errors.append("project_id must be a non-empty string")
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
        if not isinstance(task.get("title"), str) or not task["title"].strip():
            errors.append(f"{task_id}: title must be a non-empty string")
        if not isinstance(task.get("notes"), str):
            errors.append(f"{task_id}: notes must be a string")
        if task.get("status") == "completed" and not task.get("acceptance_criteria"):
            errors.append(f"{task_id}: completed task has no acceptance criteria")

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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "status", "ready"))
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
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
    elif args.command == "status":
        print(f"Project: {state['project_id']}")
        for status in sorted(STATUSES):
            if counts[status]:
                print(f"  {status}: {counts[status]}")
        print(f"  total: {len(tasks)}")
    else:
        ready = ready_tasks(state)
        if not ready:
            print("No tasks are currently ready.")
        for task in ready:
            print(f"{task['id']} [{task['department']}] {task['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
