#!/usr/bin/env python3
"""Tests for the visual QA validator and objective render checks."""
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
VALIDATOR = ROOT / "tools" / "validate_visual_qa.py"
QA_CHECKS = ROOT / "tools" / "qa_checks.py"
PNG_HEADER = bytes([137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 0])


def run_tool(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True, text=True, cwd=ROOT,
    )


def make_video(path: Path, source: str = "testsrc2", duration: int = 2, width: int = 1920, height: int = 1080) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if source == "black":
        lavfi = f"color=c=black:s={width}x{height}:r=30:d={duration}"
    else:
        lavfi = f"{source}=size={width}x{height}:rate=30:duration={duration}"
    result = subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
            "-i", lavfi,
            "-pix_fmt", "yuv420p", "-c:v", "mpeg4", "-q:v", "5", str(path),
        ],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


class VisualQaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        result = run_tool(
            GENERATOR, "--name", "qa-fixture", "--title", "QA Fixture",
            "--duration", "2", "--fps", "30", "--formats", "16:9",
            "--projects-dir", str(self.base),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.project = self.base / "qa-fixture"
        self.report_path = self.project / "production" / "qa" / "visual-report.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def load_report(self) -> dict:
        return json.loads(self.report_path.read_text(encoding="utf-8"))

    def write_report(self, report: dict) -> None:
        self.report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    def approve_report(self) -> dict:
        report = self.load_report()
        render = self.project / report["render_file"]
        render.parent.mkdir(parents=True, exist_ok=True)
        render.write_bytes(b"placeholder final render evidence")
        report["technical"].update({
            "probe_status": "passed", "video_codec": "h264", "width": 1920, "height": 1080,
            "fps": 30.0, "duration_seconds": 2.0, "frame_count": 60, "audio_stream": False,
        })
        report["automated"].update({"status": "passed", "run_at": "2026-12-29T00:00:00Z"})
        for key in report["automated"]["checks"]:
            report["automated"]["checks"][key] = "pass"
        (self.project / "renders" / "preview").mkdir(parents=True, exist_ok=True)
        for item in report["visual"]["frame_checks"]:
            image = self.project / item["image"]
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(PNG_HEADER)
            item["status"] = "pass"
        for key in report["visual"]["motion_checks"]:
            if key != "notes":
                report["visual"]["motion_checks"][key] = "pass"
        report["human_review"].update({
            "reviewer": "QA Tester", "date": "2026-12-29", "verdict": "pass",
        })
        return report

    def test_incomplete_template_returns_two(self) -> None:
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("INCOMPLETE", result.stdout)

    def test_complete_recorded_evidence_approves(self) -> None:
        self.write_report(self.approve_report())
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("APPROVED", result.stdout)

    def test_human_pass_without_automated_checks_is_incomplete(self) -> None:
        report = self.approve_report()
        report["automated"]["status"] = "not-run"
        for key in report["automated"]["checks"]:
            report["automated"]["checks"][key] = "not-run"
        report["technical"]["probe_status"] = "not-run"
        self.write_report(report)
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("automated checks are incomplete", result.stdout)

    def test_passed_frame_without_image_fails(self) -> None:
        report = self.approve_report()
        (self.project / report["visual"]["frame_checks"][0]["image"]).unlink()
        self.write_report(report)
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("evidence must exist", result.stdout)

    def test_retry_log_bound_is_enforced(self) -> None:
        report = self.approve_report()
        report["retry_log"] = [
            {"attempt": 1, "check": "blank_frames", "action": "rerender", "result": "failed"},
            {"attempt": 2, "check": "blank_frames", "action": "rerender", "result": "failed"},
            {"attempt": 3, "check": "blank_frames", "action": "rerender", "result": "failed"},
        ]
        self.write_report(report)
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("exceeds the retry bound", result.stdout)

    def test_inconsistent_automated_status_fails_structure(self) -> None:
        report = self.approve_report()
        report["automated"]["checks"]["determinism"] = "not-run"
        self.write_report(report)
        result = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("requires every required automated check", result.stdout)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe required")
    def test_qa_checks_passes_deterministic_nonblank_render(self) -> None:
        render = self.project / "renders" / "final" / "final-16x9.mp4"
        repeat = self.project / "renders" / "final" / "repeat-16x9.mp4"
        make_video(render)
        make_video(repeat)
        result = run_tool(QA_CHECKS, str(self.project), "--repeat-render", "renders/final/repeat-16x9.mp4")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = self.load_report()
        self.assertEqual(report["automated"]["status"], "passed")
        self.assertEqual(report["technical"]["width"], 1920)
        self.assertEqual(report["technical"]["fps"], 30.0)
        self.assertEqual(report["render_file"], "renders/final/final-16x9.mp4")
        self.assertEqual(report["human_review"]["verdict"], "not-reviewed")
        validation = run_tool(VALIDATOR, str(self.project))
        self.assertEqual(validation.returncode, 2, validation.stdout + validation.stderr)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe required")
    def test_qa_checks_covers_multiple_configured_formats(self) -> None:
        result = run_tool(
            GENERATOR, "--name", "multi-fixture", "--title", "Multi Fixture",
            "--duration", "2", "--fps", "30", "--formats", "9:16,1:1",
            "--projects-dir", str(self.base),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        project = self.base / "multi-fixture"
        state = json.loads((project / "production" / "state.json").read_text(encoding="utf-8"))
        post = next(t for t in state["tasks"] if t["id"] == "post-production")
        self.assertEqual(post["outputs"], [
            "renders/preview.mp4",
            "renders/final/final-9x16.mp4",
            "renders/final/final-1x1.mp4",
        ])
        make_video(project / "renders" / "final" / "final-9x16.mp4", width=1080, height=1920)
        make_video(project / "renders" / "final" / "final-1x1.mp4", width=1080, height=1080)
        make_video(project / "renders" / "final" / "repeat-9x16.mp4", width=1080, height=1920)
        result = run_tool(
            QA_CHECKS, str(project), "--repeat-render", "renders/final/repeat-9x16.mp4",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads((project / "production" / "qa" / "visual-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["automated"]["status"], "passed")
        self.assertEqual(report["automated"]["details"]["format_match"]["coverage"], {"9:16": True, "1:1": True})

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe required")
    def test_qa_checks_marks_missing_repeat_incomplete(self) -> None:
        make_video(self.project / "renders" / "final" / "final-16x9.mp4")
        result = run_tool(QA_CHECKS, str(self.project))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        report = self.load_report()
        self.assertEqual(report["automated"]["status"], "incomplete")
        self.assertEqual(report["automated"]["checks"]["determinism"], "not-run")
        self.assertTrue(any(item["check"] == "automated.determinism" for item in report["not_run"]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe required")
    def test_qa_checks_detects_blank_frames_different_repeat_and_missing_asset(self) -> None:
        render = self.project / "renders" / "final" / "final-16x9.mp4"
        repeat = self.project / "renders" / "final" / "repeat-16x9.mp4"
        make_video(render, source="black")
        make_video(repeat)
        manifest_path = self.project / "production" / "asset-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["assets"].append({"exported_file": "assets/missing.glb"})
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        result = run_tool(QA_CHECKS, str(self.project), "--repeat-render", "renders/final/repeat-16x9.mp4")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = self.load_report()
        self.assertEqual(report["automated"]["status"], "failed")
        self.assertEqual(report["automated"]["checks"]["blank_frames"], "fail")
        self.assertEqual(report["automated"]["checks"]["determinism"], "fail")
        self.assertEqual(report["automated"]["checks"]["missing_assets"], "fail")


if __name__ == "__main__":
    unittest.main()
