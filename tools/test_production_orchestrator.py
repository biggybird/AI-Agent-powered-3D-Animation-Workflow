#!/usr/bin/env python3
"""Tests for production_orchestrator.py using temporary project folders."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "production_orchestrator.py"
EXAMPLE = ROOT / "templates" / "production-state.example.json"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOOL), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


class OrchestratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name) / "demo"
        (self.project / "production" / "storyboard").mkdir(parents=True)
        self.state = self.project / "production" / "state.json"
        shutil.copy2(EXAMPLE, self.state)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_example_state_validates(self) -> None:
        result = run("validate", "--state", str(EXAMPLE))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_schema_file_is_valid_json(self) -> None:
        schema = json.loads((ROOT / "templates" / "production-state.schema.json").read_text())
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_completion_requires_approval_and_evidence(self) -> None:
        (self.project / "production" / "brief.md").write_text("# Brief\n\nPremise.\n", encoding="utf-8")
        result = run("complete", "creative-brief", "--state", str(self.state), "--note", "Brief done")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(run("verify", "--state", str(self.state)).returncode, 0)

        result = run("start", "creative-storyboard", "--state", str(self.state))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (self.project / "production" / "script.md").write_text("# Script\n\nScene one.\n", encoding="utf-8")
        (self.project / "production" / "storyboard" / "frame-01.md").write_text("Frame one.\n", encoding="utf-8")

        result = run("complete", "creative-storyboard", "--state", str(self.state))
        self.assertEqual(result.returncode, 1, "completion without approval must fail")
        self.assertIn("approve", result.stderr)

        result = run(
            "approve", "creative-storyboard", "--state", str(self.state),
            "--by", "Reviewer", "--note", "Storyboard approved",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run("complete", "creative-storyboard", "--state", str(self.state))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run("verify", "--state", str(self.state))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        state = json.loads(self.state.read_text(encoding="utf-8"))
        task = next(t for t in state["tasks"] if t["id"] == "creative-storyboard")
        kinds = sorted(item["kind"] for item in task["evidence"])
        self.assertEqual(kinds, ["directory", "file"])

        (self.project / "production" / "script.md").write_text("# Script\n\nChanged.\n", encoding="utf-8")
        result = run("verify", "--state", str(self.state))
        self.assertEqual(result.returncode, 1, "tampered evidence must fail verification")
        self.assertIn("checksum", result.stdout)

    def test_qa_delivery_completion_enforces_release_gate(self) -> None:
        state = json.loads(self.state.read_text(encoding="utf-8"))
        for task in state["tasks"]:
            if task["id"] == "post-production":
                task["status"] = "skipped"
        self.state.write_text(json.dumps(state, indent=2), encoding="utf-8")
        report = json.loads((ROOT / "templates" / "visual-qa-report.example.json").read_text(encoding="utf-8"))
        report["project_id"] = "demo"
        qa_dir = self.project / "production" / "qa"
        qa_dir.mkdir(parents=True, exist_ok=True)
        (qa_dir / "visual-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        (qa_dir / "technical-report.md").write_text("Technical QA\n", encoding="utf-8")
        (self.project / "production" / "completion-report.md").write_text("Completion\n", encoding="utf-8")

        result = run("start", "qa-delivery", "--state", str(self.state))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run(
            "approve", "qa-delivery", "--state", str(self.state),
            "--by", "Reviewer", "--note", "Final delivery approved",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = run("complete", "qa-delivery", "--state", str(self.state))
        self.assertEqual(result.returncode, 1, "incomplete visual QA must block completion")
        self.assertIn("QA release gate", result.stderr)
        updated = json.loads(self.state.read_text(encoding="utf-8"))
        task = next(t for t in updated["tasks"] if t["id"] == "qa-delivery")
        self.assertEqual(task["status"], "in_progress")

    def test_completion_rejects_unfinished_dependency_and_empty_output(self) -> None:
        result = run("complete", "creative-storyboard", "--state", str(self.state))
        self.assertEqual(result.returncode, 1)
        (self.project / "production" / "brief.md").write_text("", encoding="utf-8")
        result = run("complete", "creative-brief", "--state", str(self.state))
        self.assertEqual(result.returncode, 1)
        self.assertIn("empty", result.stderr)


if __name__ == "__main__":
    unittest.main()
