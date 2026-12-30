#!/usr/bin/env python3
"""Create a structured animation project from repository templates."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
STYLES = {"3d-cartoon", "anime-inspired", "stickman-3d-world", "low-poly", "realistic"}
FORMAT_DIMENSIONS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
FORMAT_TAGS = {"16:9": "16x9", "9:16": "9x16", "1:1": "1x1"}
CHECKPOINT_TASKS = {
    "creative-storyboard": "story",
    "asset-build": "visual_identity",
    "post-production": "preview",
    "qa-delivery": "final_delivery",
}
DISABLED_CHECKPOINT_NOTE = "Disabled by workflow.approval_checkpoints in project.config.json"


def apply_config_to_state(state: dict, config: dict) -> None:
    """Derive state outputs and approvals from project.config.json."""
    video = config.get("video", {})
    formats = video.get("output_formats")
    fps = video.get("fps")
    if not isinstance(formats, list) or not formats or not set(formats).issubset(FORMAT_DIMENSIONS):
        raise ValueError("video.output_formats must be a non-empty selection of 16:9, 9:16, 1:1")
    if fps not in (30, 60):
        raise ValueError("video.fps must be 30 or 60")
    final_suffix = "-60fps" if fps == 60 else ""
    final_outputs = ["renders/preview.mp4"] + [
        f"renders/final/final-{FORMAT_TAGS[fmt]}{final_suffix}.mp4" for fmt in formats
    ]
    checkpoints = config.get("workflow", {}).get("approval_checkpoints", {})
    if not isinstance(checkpoints, dict):
        raise ValueError("workflow.approval_checkpoints must be an object")
    for task in state.get("tasks", []):
        task_id = task.get("id")
        if task_id == "post-production":
            task["outputs"] = final_outputs
        elif task_id == "qa-delivery":
            task["inputs"] = ["renders/final/", "production/qa/visual-report.json"]
        checkpoint = CHECKPOINT_TASKS.get(task_id)
        if checkpoint is None:
            continue
        enabled = checkpoints.get(checkpoint, True)
        if not isinstance(enabled, bool):
            raise ValueError(f"workflow.approval_checkpoints.{checkpoint} must be a boolean")
        approval = task["approval"]
        approval["required"] = enabled
        approval["status"] = "pending" if enabled else "not_required"
        approval["decided_by"] = None
        approval["decided_at"] = None
        if not enabled:
            approval["note"] = DISABLED_CHECKPOINT_NOTE


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read template {path}: {exc}") from exc


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Project folder slug, e.g. robot-space-garden")
    parser.add_argument("--title", required=True, help="Human-readable project title")
    parser.add_argument("--description", default="", help="One-sentence project premise")
    parser.add_argument("--style", choices=sorted(STYLES), default="3d-cartoon")
    parser.add_argument("--duration", type=int, default=30, help="Target duration in seconds")
    parser.add_argument("--fps", type=int, choices=(30, 60), default=30, help="Output frame rate: 30 or 60 FPS (default: 30)")
    parser.add_argument("--formats", default="16:9,9:16", help="Comma-separated render formats: 16:9, 9:16, 1:1")
    parser.add_argument("--projects-dir", type=Path, default=ROOT / "projects")
    parser.add_argument("--force", action="store_true", help="Allow creation inside an existing empty directory only")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not SLUG_RE.fullmatch(args.name):
        print("ERROR: --name must be a lowercase kebab-case slug.", file=sys.stderr)
        return 2
    if args.duration < 1:
        print("ERROR: duration must be a positive integer.", file=sys.stderr)
        return 2
    output_formats = [value.strip() for value in args.formats.split(",") if value.strip()]
    supported_formats = {"16:9", "9:16", "1:1"}
    if not output_formats or len(output_formats) != len(set(output_formats)) or not set(output_formats).issubset(supported_formats):
        print("ERROR: --formats must be a comma-separated, unique selection of 16:9,9:16,1:1.", file=sys.stderr)
        return 2

    primary_width, primary_height = FORMAT_DIMENSIONS[output_formats[0]]
    project_dir = args.projects_dir.resolve() / args.name
    if project_dir.exists():
        if not args.force:
            print(f"ERROR: {project_dir} already exists. Choose another name or inspect it; use --force only for an empty directory.", file=sys.stderr)
            return 2
        if not project_dir.is_dir() or any(project_dir.iterdir()):
            print(f"ERROR: --force will not overwrite a non-empty directory: {project_dir}", file=sys.stderr)
            return 2

    try:
        config = read_json(ROOT / "templates" / "project.config.example.json")
        state = read_json(ROOT / "templates" / "production-state.example.json")
        asset_manifest = read_json(ROOT / "templates" / "asset-manifest.example.json")
        visual_qa_report = read_json(ROOT / "templates" / "visual-qa-report.example.json")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    config["project"].update({"name": args.name, "description": args.description, "title": args.title})
    config["style"].update({"pack": args.style, "selection": "manual", "manual_override": True})
    config["video"].update({
        "width": primary_width, "height": primary_height, "fps": args.fps,
        "aspect_ratio": output_formats[0],
        "duration_seconds": args.duration, "output_formats": output_formats,
    })
    state["project_id"] = args.name
    try:
        apply_config_to_state(state, config)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    asset_manifest["project_id"] = args.name
    asset_manifest["assets"] = []
    visual_qa_report["project_id"] = args.name

    try:
        project_dir.mkdir(parents=True, exist_ok=True)
        (project_dir / "production" / "storyboard").mkdir(parents=True)
        (project_dir / "production" / "qa").mkdir(parents=True)
        (project_dir / "characters").mkdir()
        (project_dir / "assets").mkdir()
        (project_dir / "src" / "scenes").mkdir(parents=True)
        shutil.copytree(ROOT / "templates" / "animation-library", project_dir / "src" / "animation")
        shutil.copy2(ROOT / "templates" / "runtime" / "package.json", project_dir / "package.json")
        shutil.copy2(ROOT / "templates" / "runtime" / "package-lock.json", project_dir / "package-lock.json")
        shutil.copy2(ROOT / "templates" / "runtime" / "tsconfig.json", project_dir / "tsconfig.json")
        shutil.copytree(ROOT / "templates" / "remotion-three", project_dir / "src" / "remotion")
        root_entry = project_dir / "src" / "remotion" / "Root.tsx"
        root_content = root_entry.read_text(encoding="utf-8")
        duration_marker = "export const DURATION_SECONDS = 10;"
        if duration_marker not in root_content:
            raise RuntimeError("Remotion Root.tsx is missing the duration template marker.")
        root_entry.write_text(root_content.replace(duration_marker, f"export const DURATION_SECONDS = {args.duration};"), encoding="utf-8")
        (project_dir / "tools").mkdir()
        shutil.copy2(ROOT / "templates" / "runtime" / "tools" / "render_all.mjs", project_dir / "tools" / "render_all.mjs")
        (project_dir / "public" / "assets").mkdir(parents=True)
        (project_dir / "renders" / "preview").mkdir(parents=True)
        (project_dir / "renders" / "final").mkdir(parents=True)

        write_text(project_dir / "README.md", f"""# {args.title}

{args.description or "Production workspace generated from AI-Agent-powered-3D-Animation-Workflow."}

## Start here

1. Read `project.config.json` and `production/brief.md`.
2. Complete `production/tool-inventory.md` after checking actual runtimes and versions.
3. Follow the repository root `instructions.md` and relevant specialist skills.
4. Track tasks in `production/state.json`; do not mark outputs complete until inspected.
5. Inspect src/remotion/README.md, verify dependencies and render the diagnostic preview before final delivery.

This workspace contains planning scaffolds, a deterministic Remotion/Three.js starter and a reusable frame-sampled animation library, not generated character assets or renders.
""")
        write_text(project_dir / "project.config.json", json.dumps(config, indent=2))
        write_text(project_dir / "production" / "state.json", json.dumps(state, indent=2))
        write_text(project_dir / "production" / "brief.md", f"""# Production brief: {args.title}

- **Project ID:** {args.name}
- **Premise:** {args.description or "[To be developed]"}
- **Visual style:** {args.style}
- **Target duration:** {args.duration} seconds
- **Frame rate:** {args.fps} FPS
- **Primary resolution:** {primary_width} × {primary_height}
- **Primary aspect ratio:** {output_formats[0]}
- **Render formats:** {", ".join(output_formats)}
- **Pipeline:** Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion

## Story and audience

[Define the intended audience, story, tone, language and emotional arc.]

## Characters and locations

[List characters, locations and recurring props.]

## Constraints and approvals

- No Blender or Blender Python.
- Verify tool availability and asset-format compatibility before production.
- Obtain configured approvals before visual identity, preview and final delivery.
- Do not install dependencies or use paid services without permission.
""")
        write_text(project_dir / "production" / "assumptions.md", """# Production assumptions

Record every default or unresolved detail here. Distinguish confirmed user decisions from assumptions. Ask only when a missing detail blocks production.
""")
        write_text(project_dir / "production" / "tool-inventory.md", """# Tool inventory

Record only verified environment facts.

| Tool | Available? | Version | Invocation/interface verified? | Test evidence | Limitations |
|---|---|---|---|---|---|
| Sculta | Not checked | | | | |
| Three.js | Not checked | | | | |
| GSAP | Not checked | | | | |
| Remotion | Not checked | | | | |
| Shot Director skill | Check local skill files | | | | |
""")
        write_text(project_dir / "production" / "story.md", "# Story\n\n[Develop the story after reviewing the brief.]")
        write_text(project_dir / "production" / "script.md", "# Script\n\n[Write dialogue, narration and action beats.]")
        write_text(project_dir / "production" / "shot-list.md", "# Shot list\n\n[Populate after storyboard and Shot Director review.]")
        write_text(project_dir / "production" / "asset-manifest.json", json.dumps(asset_manifest, indent=2))
        write_text(project_dir / "production" / "character-registry.json", json.dumps({"characters": []}, indent=2))
        write_text(project_dir / "production" / "qa" / "technical-report.md", "# Technical QA report\n\nStatus: not run. Record evidence for each check.")
        write_text(project_dir / "production" / "qa" / "visual-report.json", json.dumps(visual_qa_report, indent=2))
        write_text(project_dir / "production" / "render-bridge-report.md", "# Render bridge report\n\nStatus: not run. Record package versions, composition discovery, Studio preview, diagnostic frame renders, repeatability comparison and final render evidence. Static scaffold validation is not runtime evidence.")
        write_text(project_dir / "production" / "completion-report.md", "# Completion report\n\nStatus: not started.")
        write_text(project_dir / "production" / "storyboard" / "README.md", "# Storyboard\n\nAdd storyboard frames and shot references here.")
        write_text(project_dir / "characters" / "README.md", "# Characters\n\nCopy `_template/` into a new lowercase kebab-case character folder, edit `character.json`, then register it in `production/character-registry.json`. See the repository `docs/character-system.md` for the contract and validation command.")
        character_template = read_json(ROOT / "templates" / "character-template.json")
        write_text(project_dir / "characters" / "_template" / "character.json", json.dumps(character_template, indent=2))
        write_text(project_dir / "assets" / "README.md", "# Assets\n\nStore each reusable asset under its stable ID: source files in source/ and verified runtime exports in exports/. Register exports in production/asset-manifest.json. See docs/asset-integration.md.")
        (project_dir / "assets" / "source").mkdir()
        (project_dir / "assets" / "exports").mkdir()
        write_text(project_dir / "src" / "README.md", "# Source\n\nThree.js scene and animation source belongs here. The Remotion bridge starter is in remotion/.")
        write_text(project_dir / "public" / "README.md", "# Public assets\n\nCopy approved GLB runtime packages here under assets/<asset-id>/. Keep canonical source exports and manifests under the project assets/ folder.")
        write_text(project_dir / "renders" / "README.md", "# Renders\n\nPreview and final render directories are intentionally empty until actual renders are produced.")
    except OSError as exc:
        print(f"ERROR: Could not create project workspace: {exc}", file=sys.stderr)
        return 1

    print(f"Created project: {project_dir}")
    formats_label = ", ".join(output_formats)
    print(f"Style: {args.style} | primary {primary_width}x{primary_height} @ {args.fps} FPS | {args.duration}s | formats: {formats_label}")
    print("Created planning documents, asset/source folders, Remotion/Three.js bridge starter, reusable animation library, visual QA report template, configuration and 7-stage task graph.")
    print("No assets were generated and no external tools or packages were invoked.")
    print("Next: inspect production/brief.md and src/remotion/README.md, verify tools, then run the repository production orchestrator against this project's state.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
