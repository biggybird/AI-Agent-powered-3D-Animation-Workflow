#!/usr/bin/env python3
"""Validate repository documentation for broken links and duplicated paragraphs.

Uses only the Python standard library. Exit status is non-zero when errors are
found, making it suitable for local checks and GitHub Actions.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOC_GLOBS = ("*.md", "docs/**/*.md", "styles/**/*.md", "adapters/**/*.md")
LINK_RE = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^)\s]+)(?:\s+[^)]*)?\)")
REF_LINK_RE = re.compile(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)")
EXTERNAL_SCHEMES = {"http", "https", "mailto", "tel", "data"}
FENCED_RE = re.compile(r"^\s*(?:\x60{3,}|~{3,})")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.checked_files = 0
        self.checked_links = 0

    def error(self, message: str) -> None:
        self.errors.append(message)
        print(f"ERROR: {message}")


def markdown_files() -> list[Path]:
    files: set[Path] = set()
    for pattern in DOC_GLOBS:
        files.update(path for path in ROOT.glob(pattern) if path.is_file())
    return sorted(files)


def strip_fenced_code(text: str) -> str:
    output: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for line in text.splitlines():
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


def check_links(path: Path, content: str, report: Report) -> None:
    targets = [m.group(1) for m in LINK_RE.finditer(content)]
    targets.extend(m.group(1) for m in REF_LINK_RE.finditer(content))
    for raw_target in targets:
        target = raw_target.strip().strip("<>")
        if not target or target.startswith("#"):
            continue
        parsed = urlsplit(target)
        if parsed.scheme.lower() in EXTERNAL_SCHEMES or parsed.netloc or target.startswith("//"):
            continue
        path_text = unquote(parsed.path)
        if not path_text:
            continue
        report.checked_links += 1
        candidate = (path.parent / path_text).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            report.error(f"{path.relative_to(ROOT)}: local link escapes the repository: {raw_target}")
            continue
        if not candidate.exists():
            report.error(f"{path.relative_to(ROOT)}: broken local link '{raw_target}'")


def paragraphs(content: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    for line in content.splitlines():
        if line.strip():
            current.append(" ".join(line.split()))
        elif current:
            blocks.append(" ".join(current))
            current = []
    if current:
        blocks.append(" ".join(current))
    return blocks


def check_duplicate_paragraphs(path: Path, content: str, report: Report) -> None:
    counts = Counter(p for p in paragraphs(content) if len(p) >= 120)
    for paragraph, count in counts.items():
        if count > 1:
            preview = paragraph[:80] + ("..." if len(paragraph) > 80 else "")
            report.error(
                f"{path.relative_to(ROOT)}: duplicated paragraph ({count} times): {preview}"
            )


def check_literal_escapes(path: Path, content: str, report: Report) -> None:
    if re.search(r"\\n#{1,6} ", content):
        report.error(f"{path.relative_to(ROOT)}: contains literal '\\n' escape before a heading")


def validate(report: Report) -> None:
    files = markdown_files()
    if not files:
        report.error("no Markdown documentation files found")
        return
    for path in files:
        report.checked_files += 1
        try:
            content = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            report.error(f"{path.relative_to(ROOT)}: cannot read file: {exc}")
            continue
        stripped = strip_fenced_code(content)
        check_links(path, stripped, report)
        check_duplicate_paragraphs(path, stripped, report)
        check_literal_escapes(path, stripped, report)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", dest="json_path", help="Also write a machine-readable report")
    args = parser.parse_args()

    report = Report()
    validate(report)
    print("\nDocumentation validation summary")
    print(f"  Markdown files checked: {report.checked_files}")
    print(f"  Local links checked: {report.checked_links}")
    print(f"  Errors: {len(report.errors)}")
    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(
                {
                    "markdown_files_checked": report.checked_files,
                    "local_links_checked": report.checked_links,
                    "errors": report.errors,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
