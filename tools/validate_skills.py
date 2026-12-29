#!/usr/bin/env python3
"""Validate local agent skill packages and the pinned import manifest.

Uses only the Python standard library. Exit status is non-zero when errors are
found, making it suitable for local checks and GitHub Actions.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"
MANIFEST = ROOT / "tools" / "skill-sources.json"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIELD_RE = re.compile(r"(?m)^([A-Za-z0-9_-]+)\s*:\s*(.*?)\s*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^)\s]+)(?:\s+[^)]*)?\)")
REF_LINK_RE = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)")
EXTERNAL_SCHEMES = {"http", "https", "mailto", "tel", "data"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.checked_skills = 0
        self.checked_links = 0

    def error(self, message: str) -> None:
        self.errors.append(message)
        print(f"ERROR: {message}")

    def warning(self, message: str) -> None:
        self.warnings.append(message)
        print(f"WARN:  {message}")


def parse_frontmatter(path: Path, report: Report) -> dict[str, str] | None:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        report.error(f"{path.relative_to(ROOT)}: missing YAML frontmatter opening delimiter")
        return None
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError:
        report.error(f"{path.relative_to(ROOT)}: missing YAML frontmatter closing delimiter")
        return None
    header = "\n".join(lines[1:end])
    fields: dict[str, str] = {}
    for match in FIELD_RE.finditer(header):
        key, value = match.groups()
        fields[key] = value.strip().strip("\"'")
    for required in ("name", "description"):
        if not fields.get(required):
            report.error(f"{path.relative_to(ROOT)}: frontmatter requires non-empty '{required}'")
    return fields


def strip_fenced_code(text: str) -> str:
    lines = text.splitlines()
    output: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for line in lines:
        match = re.match(r"^\s*(?:\x60{3,}|~{3,})", line)
        if match:
            token = match.group(0).strip()
            if fence_char is None:
                fence_char, fence_len = token[0], len(token)
            elif token[0] == fence_char and len(token) >= fence_len:
                fence_char, fence_len = None, 0
            continue
        if fence_char is None:
            output.append(line)
    return "\n".join(output)


def check_target(raw_target: str, source: Path, package_root: Path, report: Report) -> None:
    target = raw_target.strip().strip("<>")
    if not target or target.startswith("#"):
        return
    parsed = urlsplit(target)
    if parsed.scheme.lower() in EXTERNAL_SCHEMES or parsed.netloc or target.startswith("//"):
        return
    path_text = unquote(parsed.path)
    if not path_text:
        return
    report.checked_links += 1
    candidate = (source.parent / path_text).resolve()
    try:
        candidate.relative_to(package_root.resolve())
    except ValueError:
        report.error(f"{source.relative_to(ROOT)}: local link escapes its skill package: {raw_target}")
        return
    if not candidate.exists():
        report.error(f"{source.relative_to(ROOT)}: broken local link '{raw_target}'")


def check_markdown_links(package_root: Path, report: Report) -> None:
    for markdown in package_root.rglob("*.md"):
        try:
            content = markdown.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            report.error(f"{markdown.relative_to(ROOT)}: cannot read Markdown file: {exc}")
            continue
        content = strip_fenced_code(content)
        targets = [m.group(1) for m in LINK_RE.finditer(content)]
        targets.extend(m.group(1) for m in REF_LINK_RE.finditer(content))
        for target in targets:
            check_target(target, markdown, package_root, report)


def validate_manifest(report: Report) -> None:
    if not MANIFEST.exists():
        report.error("tools/skill-sources.json is missing")
        return
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"tools/skill-sources.json is not valid JSON: {exc}")
        return
    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        report.error("tools/skill-sources.json must contain a non-empty 'sources' array")
        return
    for index, source in enumerate(sources):
        label = f"manifest source #{index + 1}"
        repo = source.get("repository", "")
        ref = source.get("ref", "")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
            report.error(f"{label}: invalid repository '{repo}'")
        if not re.fullmatch(r"[0-9a-fA-F]{40}", ref):
            report.error(f"{label}: ref must be a 40-character immutable commit SHA")
        root = source.get("skills_root", "")
        if not root or root.startswith("/") or ".." in Path(root).parts:
            report.error(f"{label}: unsafe or missing skills_root")
        include = source.get("include", [])
        if not isinstance(include, list) or any(not isinstance(item, str) or not item for item in include):
            report.error(f"{label}: include must be an array of non-empty skill folder names")


def validate_skills(report: Report) -> None:
    if not SKILLS_DIR.is_dir():
        report.error(".agents/skills directory is missing")
        return
    names: dict[str, list[Path]] = defaultdict(list)
    package_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    for package in package_dirs:
        skill_file = package / "SKILL.md"
        if not skill_file.is_file():
            if package.name != "README":
                report.warning(f"{package.relative_to(ROOT)}: directory has no top-level SKILL.md; treated as support folder")
            continue
        report.checked_skills += 1
        if not NAME_RE.fullmatch(package.name):
            report.error(f"{package.relative_to(ROOT)}: directory name must be lowercase kebab-case")
        fields = parse_frontmatter(skill_file, report)
        if fields:
            skill_name = fields.get("name", "")
            if skill_name != package.name:
                report.error(f"{skill_file.relative_to(ROOT)}: frontmatter name '{skill_name}' does not match directory '{package.name}'")
            names[skill_name].append(skill_file)
        if skill_file.stat().st_size == 0:
            report.error(f"{skill_file.relative_to(ROOT)}: SKILL.md is empty")
        check_markdown_links(package, report)
        for item in package.rglob("*"):
            if item.is_symlink():
                try:
                    item.resolve().relative_to(package.resolve())
                except ValueError:
                    report.error(f"{item.relative_to(ROOT)}: symlink escapes its skill package")
    for name, paths in sorted(names.items()):
        if name and len(paths) > 1:
            locations = ", ".join(str(p.relative_to(ROOT)) for p in paths)
            report.error(f"duplicate skill metadata name '{name}': {locations}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures too")
    parser.add_argument("--json", dest="json_path", help="Also write a machine-readable report")
    args = parser.parse_args()

    report = Report()
    validate_manifest(report)
    validate_skills(report)
    print("\nSkill validation summary")
    print(f"  Skill packages checked: {report.checked_skills}")
    print(f"  Local Markdown links checked: {report.checked_links}")
    print(f"  Errors: {len(report.errors)}")
    print(f"  Warnings: {len(report.warnings)}")
    if args.json_path:
        output = {
            "skill_packages_checked": report.checked_skills,
            "local_markdown_links_checked": report.checked_links,
            "errors": report.errors,
            "warnings": report.warnings,
            "passed": not report.errors and (not args.strict or not report.warnings),
        }
        Path(args.json_path).write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    return 1 if report.errors or (args.strict and report.warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
