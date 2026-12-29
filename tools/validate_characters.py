#!/usr/bin/env python3
"""Validate a project's character registry and canonical character definitions."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED_IDENTITY = ("silhouette", "proportions", "palette", "face", "distinctive_features")
REQUIRED_CONTINUITY = ("canonical_height_units", "ground_contact", "screen_orientation", "identity_invariants")


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        errors.append(f"{path}: cannot read file: {exc}")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
    return None


def safe_project_file(project: Path, raw: str, label: str, errors: list[str]) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        errors.append(f"{label}: expected a non-empty project-relative path")
        return None
    candidate = (project / raw).resolve()
    try:
        candidate.relative_to(project.resolve())
    except ValueError:
        errors.append(f"{label}: path escapes the project directory: {raw}")
        return None
    if not candidate.is_file():
        errors.append(f"{label}: referenced file does not exist: {raw}")
        return None
    return candidate


def validate_character(project: Path, entry: dict, seen: set[str], errors: list[str]) -> None:
    char_id = entry.get("id")
    if not isinstance(char_id, str) or not SLUG.fullmatch(char_id):
        errors.append(f"registry entry: id must be a lowercase kebab-case slug, got {char_id!r}")
        return
    if char_id in seen:
        errors.append(f"duplicate character id: {char_id}")
    seen.add(char_id)

    definition_path = safe_project_file(project, entry.get("definition"), f"{char_id}.definition", errors)
    if definition_path is None:
        return
    data = load_json(definition_path, errors)
    if not isinstance(data, dict):
        errors.append(f"{char_id}: character definition must be a JSON object")
        return

    for key in ("schema_version", "id", "display_name", "role", "medium", "visual_identity", "rig", "continuity", "expressions", "actions", "asset_files"):
        if key not in data:
            errors.append(f"{char_id}: missing required field {key!r}")
    if data.get("schema_version") != 1:
        errors.append(f"{char_id}: schema_version must be 1")
    if data.get("id") != char_id:
        errors.append(f"{char_id}: definition id {data.get('id')!r} does not match registry id")
    if not isinstance(data.get("display_name"), str) or not data["display_name"].strip():
        errors.append(f"{char_id}: display_name must be a non-empty string")
    if data.get("medium") not in {"2d-vector-in-3d", "3d-mesh", "2d-overlay"}:
        errors.append(f"{char_id}: medium must be 2d-vector-in-3d, 3d-mesh, or 2d-overlay")

    identity = data.get("visual_identity")
    if not isinstance(identity, dict):
        errors.append(f"{char_id}: visual_identity must be an object")
    else:
        for key in REQUIRED_IDENTITY:
            if key not in identity:
                errors.append(f"{char_id}: visual_identity missing {key!r}")
        if not isinstance(identity.get("palette"), list) or not identity.get("palette"):
            errors.append(f"{char_id}: visual_identity.palette must contain at least one color")

    continuity = data.get("continuity")
    if not isinstance(continuity, dict):
        errors.append(f"{char_id}: continuity must be an object")
    else:
        for key in REQUIRED_CONTINUITY:
            if key not in continuity:
                errors.append(f"{char_id}: continuity missing {key!r}")
        height = continuity.get("canonical_height_units")
        if not isinstance(height, (int, float)) or isinstance(height, bool) or height <= 0:
            errors.append(f"{char_id}: canonical_height_units must be a positive number")

    rig = data.get("rig")
    if not isinstance(rig, dict) or not isinstance(rig.get("controls"), list) or not rig.get("controls"):
        errors.append(f"{char_id}: rig.controls must be a non-empty list")

    for field in ("expressions", "actions"):
        items = data.get(field)
        if not isinstance(items, list) or not items:
            errors.append(f"{char_id}: {field} must be a non-empty list")
            continue
        ids = []
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
                errors.append(f"{char_id}: each {field} item needs a non-empty id")
                continue
            ids.append(item["id"])
            if not isinstance(item.get("description"), str) or not item["description"].strip():
                errors.append(f"{char_id}: {field} item {item['id']!r} needs a description")
        if len(ids) != len(set(ids)):
            errors.append(f"{char_id}: {field} contains duplicate ids")

    assets = data.get("asset_files")
    if not isinstance(assets, dict):
        errors.append(f"{char_id}: asset_files must be an object")
    else:
        source = assets.get("source")
        if source is not None:
            safe_project_file(project, source, f"{char_id}.asset_files.source", errors)
        for collection in ("exports", "references"):
            values = assets.get(collection, [])
            if not isinstance(values, list):
                errors.append(f"{char_id}: asset_files.{collection} must be a list")
                continue
            for index, raw in enumerate(values):
                safe_project_file(project, raw, f"{char_id}.asset_files.{collection}[{index}]", errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project root containing production/character-registry.json")
    args = parser.parse_args()
    project = args.project.resolve()
    registry_path = project / "production" / "character-registry.json"
    errors: list[str] = []
    registry = load_json(registry_path, errors)
    if not isinstance(registry, dict):
        errors.append("registry must be a JSON object")
    elif not isinstance(registry.get("characters"), list):
        errors.append("registry.characters must be a list")
    else:
        seen: set[str] = set()
        for entry in registry["characters"]:
            if not isinstance(entry, dict):
                errors.append("each registry entry must be an object")
                continue
            validate_character(project, entry, seen, errors)

    if errors:
        print("Character validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    count = len(registry["characters"])
    print(f"Character validation PASSED: {count} registered character(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
