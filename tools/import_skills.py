#!/usr/bin/env python3
"""Bulk-import complete agent skill folders from pinned public GitHub repositories.

Usage:
  python tools/import_skills.py
  python tools/import_skills.py --source CloudAI-X/threejs-skills --ref <commit-sha>
  python tools/import_skills.py --dry-run

The importer preserves each selected skill directory, skips existing skills by
default, rejects unsafe archive paths, records SHA-256 hashes, and regenerates
the imported-skill section in .agents/skills/README.md.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import tarfile
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "tools" / "skill-sources.json"
SKILLS_DIR = ROOT / ".agents" / "skills"
CATALOG = SKILLS_DIR / "README.md"
REPORT = ROOT / "tools" / "skill-import-report.json"
START = "<!-- BEGIN AUTO-IMPORTED SKILLS -->"
END = "<!-- END AUTO-IMPORTED SKILLS -->"


def safe_member(name: str) -> PurePosixPath | None:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts:
        return None
    return path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download_archive(repo: str, ref: str) -> tarfile.TarFile:
    url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    request = urllib.request.Request(url, headers={"User-Agent": "animation-workflow-skill-importer/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = response.read()
    return tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz")


def read_description(content: bytes) -> str:
    text = content.decode("utf-8", errors="replace")
    match = re.search(r"(?ms)^description:\s*(.+?)(?:\n[A-Za-z_-]+:|\n---)", text)
    if match:
        return " ".join(match.group(1).strip().strip('"').strip("'").split())[:240]
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and line != "---":
            return line[:180]
    return "Imported skill"


def load_manifest(args: argparse.Namespace) -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if args.source:
        data = {"sources": [{"repository": args.source, "ref": args.ref, "skills_root": args.skills_root, "include": args.skills or [], "exclude": [], "target_prefix": ""}]}
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", help="Override manifest with one owner/repository")
    parser.add_argument("--ref", help="Immutable commit SHA or tag for --source")
    parser.add_argument("--skills-root", default="skills", help="Skills directory inside source repository")
    parser.add_argument("--skills", nargs="*", help="Optional skill folder names; default imports all valid skills")
    parser.add_argument("--overwrite", action="store_true", help="Replace matching local skill folders")
    parser.add_argument("--dry-run", action="store_true", help="Report planned changes without writing files")
    args = parser.parse_args()

    config = load_manifest(args)
    if args.source and not args.ref:
        parser.error("--ref is required with --source")

    results = []
    for source in config.get("sources", []):
        repo, ref = source["repository"], source["ref"]
        root = source.get("skills_root", "skills").strip("/")
        root_parts = PurePosixPath(root).parts
        include = set(source.get("include", []))
        exclude = set(source.get("exclude", []))
        prefix = source.get("target_prefix", "").strip("/")
        print(f"Fetching {repo}@{ref} ...")
        try:
            archive = download_archive(repo, ref)
        except Exception as exc:
            results.append({"repository": repo, "ref": ref, "status": "source-error", "error": str(exc)})
            print(f"  ERROR: {exc}", file=sys.stderr)
            continue

        members = {}
        try:
            for member in archive.getmembers():
                safe = safe_member(member.name)
                if not safe or not member.isfile():
                    continue
                parts = safe.parts
                if len(parts) < 3:
                    continue
                # GitHub archive has one top-level directory.
                relative = PurePosixPath(*parts[1:])
                if not relative.parts or tuple(relative.parts[:len(root_parts)]) != root_parts:
                    continue
                remainder = relative.parts[len(root_parts):]
                if len(remainder) < 2:
                    continue
                skill_name = remainder[0]
                if include and skill_name not in include:
                    continue
                if skill_name in exclude:
                    continue
                relative_file = "/".join(remainder[1:])
                # EVAL.md files are repository-only scoring guides, not runtime skill content.
                if PurePosixPath(relative_file).name == "EVAL.md":
                    continue
                extracted = archive.extractfile(member)
                if extracted:
                    members.setdefault(skill_name, {})[relative_file] = extracted.read()
        finally:
            archive.close()

        for skill_name, files in sorted(members.items()):
            if "SKILL.md" not in files:
                continue
            target_name = f"{prefix}-{skill_name}" if prefix else skill_name
            target = SKILLS_DIR / target_name
            if target.exists() and not args.overwrite:
                results.append({"repository": repo, "ref": ref, "skill": target_name, "status": "skipped-existing", "files": len(files)})
                print(f"  SKIP  {target_name} (already exists)")
                continue
            description = read_description(files["SKILL.md"])
            file_hashes = {}
            for relative_path, content in sorted(files.items()):
                destination = target / relative_path
                file_hashes[relative_path] = sha256(content)
                if not args.dry_run:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(content)
            results.append({
                "repository": repo, "ref": ref, "skill": target_name,
                "source_path": f"{root}/{skill_name}", "status": "imported",
                "description": description, "files": len(files), "sha256": file_hashes
            })
            print(f"  {'PLAN' if args.dry_run else 'IMPORTED'} {target_name} ({len(files)} files)")

    imported = [r for r in results if r["status"] == "imported"]
    if not args.dry_run:
        prior = CATALOG.read_text(encoding="utf-8") if CATALOG.exists() else "# Skill Catalog\n"
        block_lines = [START, "## Imported skill packages", "", "| Skill | Source | Files |", "|---|---|---:|"]
        for item in sorted([r for r in results if r["status"] in ("imported", "skipped-existing")], key=lambda x: x["skill"]):
            source = f'[{item["repository"]}@{item["ref"][:12]}](https://github.com/{item["repository"]}/tree/{item["ref"]}/{item.get("source_path", "skills/" + item["skill"])})'
            block_lines.append(f'| `{item["skill"]}` | {source} | {item["files"]} |')
        block_lines.extend([END, ""])
        block = "\n".join(block_lines)
        if START in prior and END in prior:
            before = prior.split(START, 1)[0].rstrip()
            after = prior.split(END, 1)[1].lstrip("\n")
            updated = before + "\n\n" + block + after
        else:
            updated = prior.rstrip() + "\n\n" + block
        CATALOG.write_text(updated, encoding="utf-8")
        REPORT.write_text(json.dumps({"results": results}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\nImported: {len(imported)} | Skipped: {sum(r['status']=='skipped-existing' for r in results)} | Errors: {sum(r['status']=='source-error' for r in results)}")
    return 1 if any(r["status"] == "source-error" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
