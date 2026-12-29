#!/usr/bin/env python3
"""Validate project asset manifests and the integrity of exported GLB files."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA_VERSION = 2
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
GLB_MAGIC, GLB_JSON_CHUNK, GLB_BIN_CHUNK = 0x46546C67, 0x4E4F534A, 0x004E4942
STATUSES = {"source-only", "exported", "import-tested", "approved", "blocked"}
ORIGINS = {"sculta-generated", "external-import", "procedural", "hand-authored"}


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        errors.append(f"{path}: cannot read file: {exc}")
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
    return None


def project_file(project: Path, raw: str, label: str, errors: list[str]) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        errors.append(f"{label}: expected a non-empty project-relative path")
        return None
    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc or raw.startswith(("/", "\\")):
        errors.append(f"{label}: only project-relative local paths are allowed: {raw}")
        return None
    candidate = (project / raw).resolve()
    try:
        candidate.relative_to(project.resolve())
    except ValueError:
        errors.append(f"{label}: path escapes project directory: {raw}")
        return None
    if not candidate.is_file():
        errors.append(f"{label}: file does not exist: {raw}")
        return None
    return candidate


def inspect_glb(path: Path, label: str, errors: list[str]) -> dict | None:
    try:
        data = path.read_bytes()
    except OSError as exc:
        errors.append(f"{label}: cannot read GLB: {exc}")
        return None
    if len(data) < 20:
        errors.append(f"{label}: GLB is too small for a header and JSON chunk")
        return None
    magic, version, declared_length = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC:
        errors.append(f"{label}: invalid GLB magic header")
        return None
    if version != 2:
        errors.append(f"{label}: GLB version must be 2, got {version}")
        return None
    if declared_length != len(data):
        errors.append(f"{label}: declared length {declared_length} differs from actual {len(data)}")
        return None
    offset, document, has_bin = 12, None, False
    while offset < len(data):
        if offset + 8 > len(data):
            errors.append(f"{label}: truncated GLB chunk header")
            return None
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        end = offset + chunk_length
        if end > len(data):
            errors.append(f"{label}: GLB chunk exceeds file boundary")
            return None
        chunk = data[offset:end]
        if chunk_type == GLB_JSON_CHUNK:
            if document is not None:
                errors.append(f"{label}: multiple JSON chunks found")
                return None
            try:
                document = json.loads(chunk.decode("utf-8").rstrip(" \t\r\n\0"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"{label}: invalid GLB JSON chunk: {exc}")
                return None
        elif chunk_type == GLB_BIN_CHUNK:
            has_bin = True
        offset = end
    if document is None:
        errors.append(f"{label}: missing GLB JSON chunk")
        return None
    if document.get("asset", {}).get("version") != "2.0":
        errors.append(f"{label}: glTF asset.version must be '2.0'")
    for index, buffer in enumerate(document.get("buffers", [])):
        if buffer.get("uri"):
            errors.append(f"{label}: buffer #{index} has external URI; bundle dependencies into GLB")
        elif not has_bin and buffer.get("byteLength", 0) > 0:
            errors.append(f"{label}: binary buffer declared but BIN chunk is missing")
    for index, image in enumerate(document.get("images", [])):
        if image.get("uri"):
            errors.append(f"{label}: image #{index} has external URI; bundle textures into GLB")
    animations = [
        item.get("name") or f"animation_{index}"
        for index, item in enumerate(document.get("animations", []))
        if isinstance(item, dict)
    ]
    return {
        "meshes": len(document.get("meshes", [])),
        "materials": len(document.get("materials", [])),
        "nodes": len(document.get("nodes", [])),
        "skins": len(document.get("skins", [])),
        "animations": animations,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def validate_provenance(asset_id: str, provenance: object, errors: list[str]) -> None:
    if not isinstance(provenance, dict):
        errors.append(f"{asset_id}: provenance must be an object")
        return
    origin = provenance.get("origin")
    if origin not in ORIGINS:
        errors.append(f"{asset_id}: provenance.origin must be one of {sorted(ORIGINS)}")
    for field in ("creator", "license"):
        value = provenance.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{asset_id}: provenance.{field} must be a non-empty string")
    source_url = provenance.get("source_url")
    if source_url is not None and not isinstance(source_url, str):
        errors.append(f"{asset_id}: provenance.source_url must be null or a string")
    if "notes" in provenance and not isinstance(provenance["notes"], str):
        errors.append(f"{asset_id}: provenance.notes must be a string")


def validate_capabilities(asset_id: str, capabilities: object, errors: list[str]) -> dict:
    if not isinstance(capabilities, dict):
        errors.append(f"{asset_id}: capabilities must be an object")
        return {"rigged": False, "skinned": False, "animated": False, "animation_clips": []}
    values = {}
    for field in ("rigged", "skinned", "animated"):
        value = capabilities.get(field)
        if not isinstance(value, bool):
            errors.append(f"{asset_id}: capabilities.{field} must be a boolean")
            value = False
        values[field] = value
    clips = capabilities.get("animation_clips")
    if not isinstance(clips, list) or any(not isinstance(c, str) or not c.strip() for c in clips):
        errors.append(f"{asset_id}: capabilities.animation_clips must be an array of non-empty strings")
        clips = []
    if len(clips) != len(set(clips)):
        errors.append(f"{asset_id}: capabilities.animation_clips contains duplicates")
    if values["skinned"] and not values["rigged"]:
        errors.append(f"{asset_id}: capabilities.skinned requires capabilities.rigged true")
    if values["animated"] and not clips:
        errors.append(f"{asset_id}: capabilities.animated requires at least one listed animation clip")
    if clips and not values["animated"]:
        errors.append(f"{asset_id}: listed animation_clips require capabilities.animated true")
    values["animation_clips"] = clips
    return values


def validate_asset(project: Path, entry: dict, seen: set[str], errors: list[str]) -> None:
    asset_id = entry.get("id")
    if not isinstance(asset_id, str) or not SLUG.fullmatch(asset_id):
        errors.append(f"asset entry: id must be lowercase kebab-case, got {asset_id!r}")
        return
    if asset_id in seen:
        errors.append(f"duplicate asset id: {asset_id}")
    seen.add(asset_id)
    for field in (
        "display_name", "role", "source_tool", "format", "status", "coordinate_system",
        "transform", "expected", "provenance", "capabilities",
    ):
        if field not in entry:
            errors.append(f"{asset_id}: missing required field {field!r}")
    if not isinstance(entry.get("display_name"), str) or not entry["display_name"].strip():
        errors.append(f"{asset_id}: display_name must be non-empty")
    if not isinstance(entry.get("source_tool"), str) or not entry["source_tool"].strip():
        errors.append(f"{asset_id}: source_tool must be a non-empty string")
    if entry.get("format") != "glb":
        errors.append(f"{asset_id}: this validator currently supports bundled GLB exports only")
        return
    if entry.get("status") not in STATUSES:
        errors.append(f"{asset_id}: invalid lifecycle status")

    validate_provenance(asset_id, entry.get("provenance"), errors)
    provenance = entry.get("provenance") if isinstance(entry.get("provenance"), dict) else {}
    origin = provenance.get("origin")
    source_tool = entry.get("source_tool") if isinstance(entry.get("source_tool"), str) else ""
    capabilities = validate_capabilities(asset_id, entry.get("capabilities"), errors)

    is_sculta_tool = source_tool.casefold() == "sculta"
    if is_sculta_tool and origin != "sculta-generated":
        errors.append(f"{asset_id}: source_tool Sculta requires provenance.origin 'sculta-generated'")
    if origin == "sculta-generated" and not is_sculta_tool:
        errors.append(f"{asset_id}: provenance.origin 'sculta-generated' requires source_tool 'Sculta'")
    if origin == "sculta-generated" or is_sculta_tool:
        if capabilities["rigged"] or capabilities["skinned"] or capabilities["animated"] or capabilities["animation_clips"]:
            errors.append(
                f"{asset_id}: Sculta is documented as static geometry only; rigged/skinned/animated assets "
                "must use provenance.origin 'external-import' or another non-Sculta source with a documented, tested rig route"
            )
        source_file = entry.get("source_file")
        if not isinstance(source_file, str) or not source_file.strip():
            errors.append(f"{asset_id}: Sculta-generated assets require source_file for the editable Sculta source")
        else:
            project_file(project, source_file, f"{asset_id}.source_file", errors)
    else:
        if capabilities["rigged"] or capabilities["skinned"] or capabilities["animated"]:
            if origin not in {"external-import", "hand-authored", "procedural"}:
                errors.append(f"{asset_id}: rigged asset requires a documented non-Sculta provenance origin")
        if entry.get("source_file") is not None:
            project_file(project, entry.get("source_file"), f"{asset_id}.source_file", errors)

    coords = entry.get("coordinate_system")
    if not isinstance(coords, dict):
        errors.append(f"{asset_id}: coordinate_system must be an object")
    else:
        if coords.get("export_up_axis") != "Y":
            errors.append(f"{asset_id}: glTF export_up_axis must be Y")
        if coords.get("units") != "meters":
            errors.append(f"{asset_id}: normalized runtime units must be meters")
        if not isinstance(coords.get("source_up_axis"), str):
            errors.append(f"{asset_id}: source_up_axis must be recorded")
    transform = entry.get("transform")
    if not isinstance(transform, dict):
        errors.append(f"{asset_id}: transform must be an object")
    else:
        scale = transform.get("scale")
        if not isinstance(scale, (int, float)) or isinstance(scale, bool) or scale <= 0:
            errors.append(f"{asset_id}: transform.scale must be positive")
        for field in ("rotation_degrees", "position"):
            vector = transform.get(field)
            if not isinstance(vector, list) or len(vector) != 3 or any(not isinstance(v, (int, float)) for v in vector):
                errors.append(f"{asset_id}: transform.{field} must contain three numbers")
    expected = entry.get("expected")
    if not isinstance(expected, dict):
        errors.append(f"{asset_id}: expected must be an object")
        expected = {}
    for field in ("meshes_min", "materials_min"):
        value = expected.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            errors.append(f"{asset_id}: expected.{field} must be a non-negative integer")
    exported = project_file(project, entry.get("exported_file"), f"{asset_id}.exported_file", errors)
    if exported is None:
        return
    if exported.suffix.lower() != ".glb":
        errors.append(f"{asset_id}: exported_file must use .glb extension")
        return
    info = inspect_glb(exported, asset_id, errors)
    if info is None:
        return
    meshes_min = expected.get("meshes_min")
    materials_min = expected.get("materials_min")
    if not isinstance(meshes_min, int) or isinstance(meshes_min, bool) or meshes_min < 0:
        meshes_min = 0
    if not isinstance(materials_min, int) or isinstance(materials_min, bool) or materials_min < 0:
        materials_min = 0
    if info["meshes"] < meshes_min:
        errors.append(f"{asset_id}: found {info['meshes']} meshes, expected at least {meshes_min}")
    if info["materials"] < materials_min:
        errors.append(f"{asset_id}: found {info['materials']} materials, expected at least {materials_min}")

    if capabilities["skinned"] and info["skins"] < 1:
        errors.append(f"{asset_id}: manifest claims capabilities.skinned but GLB has no skins")
    if not capabilities["skinned"] and info["skins"] > 0:
        errors.append(f"{asset_id}: GLB contains {info['skins']} skin(s) but capabilities.skinned is false")
    if capabilities["animated"]:
        if not info["animations"]:
            errors.append(f"{asset_id}: manifest claims capabilities.animated but GLB has no animation clips")
        missing_clips = [clip for clip in capabilities["animation_clips"] if clip not in info["animations"]]
        if missing_clips:
            errors.append(f"{asset_id}: listed animation clips not found in GLB: {', '.join(missing_clips)}")
    elif info["animations"]:
        errors.append(
            f"{asset_id}: GLB contains {len(info['animations'])} animation clip(s) but capabilities.animated is false"
        )

    integrity = entry.get("integrity", {})
    if isinstance(integrity, dict):
        if integrity.get("sha256") and integrity["sha256"].lower() != info["sha256"]:
            errors.append(f"{asset_id}: SHA-256 does not match manifest")
        if integrity.get("file_size_bytes") is not None and integrity["file_size_bytes"] != info["bytes"]:
            errors.append(f"{asset_id}: file_size_bytes does not match export")
    runtime = entry.get("runtime_test", {})
    if not isinstance(runtime, dict):
        errors.append(f"{asset_id}: runtime_test must be an object")
        runtime = {}
    for field in ("rig_verified", "skinned_mesh_verified", "animations_verified"):
        if field in runtime and not isinstance(runtime[field], bool):
            errors.append(f"{asset_id}: runtime_test.{field} must be a boolean")
    if entry.get("status") in {"import-tested", "approved"}:
        if runtime.get("status") not in {"passed", "approved"}:
            errors.append(f"{asset_id}: runtime verification status is not passed/approved")
        elif not runtime.get("threejs_version") or not runtime.get("test_scene"):
            errors.append(f"{asset_id}: runtime evidence needs Three.js version and test scene")
        if capabilities["rigged"] and runtime.get("rig_verified") is not True:
            errors.append(f"{asset_id}: rigged asset requires runtime_test.rig_verified true before import-tested")
        if capabilities["skinned"] and runtime.get("skinned_mesh_verified") is not True:
            errors.append(f"{asset_id}: skinned asset requires runtime_test.skinned_mesh_verified true before import-tested")
        if capabilities["animated"] and runtime.get("animations_verified") is not True:
            errors.append(f"{asset_id}: animated asset requires runtime_test.animations_verified true before import-tested")
    print(
        f"  {asset_id}: {info['meshes']} mesh(es), {info['materials']} material(s), "
        f"{info['skins']} skin(s), {len(info['animations'])} animation(s), "
        f"{info['bytes']} bytes, SHA-256 {info['sha256']}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project root containing production/asset-manifest.json")
    args = parser.parse_args()
    project = args.project.resolve()
    errors: list[str] = []
    manifest = load_json(project / "production" / "asset-manifest.json", errors)
    if not isinstance(manifest, dict):
        errors.append("asset manifest must be a JSON object")
    else:
        if manifest.get("schema_version") != SCHEMA_VERSION:
            errors.append(f"asset manifest schema_version must be {SCHEMA_VERSION}")
        if not isinstance(manifest.get("project_id"), str) or not manifest["project_id"].strip():
            errors.append("asset manifest project_id must be non-empty")
        assets = manifest.get("assets")
        if not isinstance(assets, list):
            errors.append("asset manifest assets must be a list")
        else:
            print(f"Validating {len(assets)} asset(s)...")
            seen: set[str] = set()
            for entry in assets:
                if not isinstance(entry, dict):
                    errors.append("each asset entry must be an object")
                else:
                    validate_asset(project, entry, seen, errors)
    if errors:
        print("\nAsset validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Asset validation PASSED. A real Three.js import and visual inspection are still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
