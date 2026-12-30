#!/usr/bin/env python3
"""Tests that project.config.json drives generated workspace paths and state."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "tools" / "create_project.py"
sys.path.insert(0, str(ROOT / "tools"))
import create_project  # noqa: E402
import qa_checks  # noqa: E402


class ProjectConfigTests(unittest.TestCase):
    def test_generated_config_and_state_agree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            projects_dir = Path(tmp) / "projects"
            result = subprocess.run(
                [
                    sys.executable, str(GENERATOR),
                    "--name", "config-truth",
                    "--title", "Config Truth",
                    "--description", "Config and state must agree.",
                    "--style", "stickman-3d-world",
                    "--duration", "45",
                    "--fps", "60",
                    "--formats", "9:16,1:1",
                    "--projects-dir", str(projects_dir),
                ],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            project = projects_dir / "config-truth"
            config = json.loads((project / "project.config.json").read_text(encoding="utf-8"))
            state = json.loads((project / "production" / "state.json").read_text(encoding="utf-8"))

            self.assertEqual(config["project"]["title"], "Config Truth")
            self.assertEqual(config["project"]["description"], "Config and state must agree.")
            self.assertEqual(config["video"]["fps"], 60)
            self.assertEqual(config["video"]["output_formats"], ["9:16", "1:1"])
            self.assertEqual(
                (config["video"]["width"], config["video"]["height"], config["video"]["aspect_ratio"]),
                (1080, 1920, "9:16"),
            )
            self.assertEqual(config["output"]["root"], "./renders")
            self.assertEqual(config["output"]["previews"], "./renders/preview")
            self.assertEqual(config["output"]["final"], "./renders/final")
            self.assertNotIn("./output", json.dumps(config))

            tasks = {task["id"]: task for task in state["tasks"]}
            expected_finals = [
                "renders/final/final-9x16-60fps.mp4",
                "renders/final/final-1x1-60fps.mp4",
            ]
            self.assertEqual(tasks["post-production"]["outputs"], ["renders/preview.mp4", *expected_finals])
            self.assertEqual(tasks["qa-delivery"]["inputs"], ["renders/final/", "production/qa/visual-report.json"])
            self.assertEqual(qa_checks.default_renders(config), expected_finals)

            for task_id in ("creative-storyboard", "asset-build", "post-production", "qa-delivery"):
                approval = tasks[task_id]["approval"]
                self.assertTrue(approval["required"], task_id)
                self.assertEqual(approval["status"], "pending", task_id)
                self.assertIsNone(approval["decided_by"], task_id)
                self.assertIsNone(approval["decided_at"], task_id)
            self.assertFalse(tasks["creative-brief"]["approval"]["required"])
            self.assertEqual(tasks["creative-brief"]["approval"]["status"], "not_required")

    def test_disabled_checkpoints_update_state_approvals(self) -> None:
        config = json.loads((ROOT / "templates" / "project.config.example.json").read_text(encoding="utf-8"))
        state = json.loads((ROOT / "templates" / "production-state.example.json").read_text(encoding="utf-8"))
        config["video"]["output_formats"] = ["16:9"]
        config["video"]["fps"] = 30
        config["workflow"]["approval_checkpoints"]["story"] = False
        config["workflow"]["approval_checkpoints"]["preview"] = False

        create_project.apply_config_to_state(state, config)
        tasks = {task["id"]: task for task in state["tasks"]}

        self.assertEqual(tasks["post-production"]["outputs"], ["renders/preview.mp4", "renders/final/final-16x9.mp4"])
        for task_id in ("creative-storyboard", "post-production"):
            approval = tasks[task_id]["approval"]
            self.assertFalse(approval["required"], task_id)
            self.assertEqual(approval["status"], "not_required", task_id)
            self.assertIsNone(approval["decided_by"], task_id)
            self.assertIsNone(approval["decided_at"], task_id)
            self.assertEqual(approval["note"], create_project.DISABLED_CHECKPOINT_NOTE)
        for task_id in ("asset-build", "qa-delivery"):
            approval = tasks[task_id]["approval"]
            self.assertTrue(approval["required"], task_id)
            self.assertEqual(approval["status"], "pending", task_id)

    def test_invalid_config_checkpoint_rejected(self) -> None:
        config = json.loads((ROOT / "templates" / "project.config.example.json").read_text(encoding="utf-8"))
        state = json.loads((ROOT / "templates" / "production-state.example.json").read_text(encoding="utf-8"))
        config["workflow"]["approval_checkpoints"]["story"] = "yes"
        with self.assertRaises(ValueError):
            create_project.apply_config_to_state(state, config)


if __name__ == "__main__":
    unittest.main()
