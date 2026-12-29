#!/usr/bin/env python3
"""Tests for make_diagnostics.py diagnostic frame and contact-sheet extraction."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "tools" / "create_project.py"
DIAGNOSTICS = ROOT / "tools" / "make_diagnostics.py"
VALIDATOR = ROOT / "tools" / "validate_visual_qa.py"
PNG_HEADER = bytes([137, 80, 78, 71, 13, 10, 26, 10])


def run_tool(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True, text=True, cwd=ROOT,
    )


def make_video(path: Path, duration: int = 2, width: int = 1920, height: int = 1080) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
            "-i", f"testsrc2=size={width}x{height}:rate=30:duration={duration}",
            "-pix_fmt", "yuv420p", "-c:v", "mpeg4", "-q:v", "5", str(path),
        ],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe required")
class MakeDiagnosticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        result = run_tool(
            GENERATOR, "--name", "diag-fixture", "--title", "Diag Fixture",
            "--duration", "2", "--fps", "30", "--formats", "16:9",
            "--projects-dir", str(self.base),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.project = self.base / "diag-fixture"
        self.report_path = self.project / "production" / "qa" / "visual-report.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_explicit_frames_update_report_and_build_contact_sheet(self) -> None:
        video = self.project / "renders" / "final" / "final-16x9.mp4"
        make_video(video)
        report_before = json.loads(self.report_path.read_text(encoding="utf-8"))
        result = run_tool(
            DIAGNOSTICS, str(self.project),
            "--video", "renders/final/final-16x9.mp4",
            "--frame", "0", "--frame", "30", "--frame", "59",
            "--columns", "3", "--update-report",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out_dir = self.project / "renders" / "preview" / "diagnostics" / "final-16x9"
        manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual([item["frame"] for item in manifest["frames"]], [0, 30, 59])
        self.assertEqual(manifest["grid"], {"columns": 3, "rows": 1})
        self.assertEqual(manifest["review_status"], "not-reviewed")
        self.assertEqual(manifest["video"], "renders/final/final-16x9.mp4")
        for entry in manifest["frames"]:
            image = self.project / entry["image"]
            self.assertTrue(image.is_file(), image)
            self.assertTrue(image.read_bytes().startswith(PNG_HEADER), image)
        sheet = self.project / manifest["contact_sheet"]
        self.assertTrue(sheet.is_file(), sheet)
        self.assertTrue(sheet.read_bytes().startswith(PNG_HEADER), sheet)

        report = json.loads(self.report_path.read_text(encoding="utf-8"))
        self.assertEqual([item["frame"] for item in report["visual"]["frame_checks"]], [0, 30, 59])
        self.assertTrue(all(item["status"] == "not-reviewed" for item in report["visual"]["frame_checks"]))
        self.assertEqual(report["visual"]["findings"], report_before["visual"]["findings"])
        self.assertEqual(report["human_review"], report_before["human_review"])
        validation = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(validation.returncode, 2, validation.stdout + validation.stderr)
        self.assertNotIn("FAILED", validation.stdout)

    def test_default_video_and_evenly_spaced_frames(self) -> None:
        make_video(self.project / "renders" / "final" / "final-16x9.mp4")
        before = self.report_path.read_text(encoding="utf-8")
        result = run_tool(DIAGNOSTICS, str(self.project))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out_dir = self.project / "renders" / "preview" / "diagnostics" / "final-16x9"
        manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
        frames = [item["frame"] for item in manifest["frames"]]
        self.assertEqual(len(frames), 6)
        self.assertEqual((frames[0], frames[-1]), (0, 59))
        self.assertEqual(frames, sorted(set(frames)))
        self.assertEqual(self.report_path.read_text(encoding="utf-8"), before)

    def test_rejects_out_of_range_frame_and_external_video(self) -> None:
        make_video(self.project / "renders" / "final" / "final-16x9.mp4")
        result = run_tool(DIAGNOSTICS, str(self.project), "--frame", "60")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        result = run_tool(DIAGNOSTICS, str(self.project), "--video", "../outside.mp4")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("inside the project", result.stderr)


if __name__ == "__main__":
    unittest.main()
