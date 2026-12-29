#!/usr/bin/env python3
"""Tests for validate_assets.py provenance, capabilities and GLB checks."""
from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "validate_assets.py"


def build_glb(path: Path, document: dict) -> None:
    payload = json.dumps(document, separators=(",", ":")).encode("utf-8")
    payload += b" " * ((4 - len(payload) % 4) % 4)
    total = 12 + 8 + len(payload)
    data = struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(payload), 0x4E4F534A) + payload
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def static_document() -> dict:
    return {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {}}]}],
        "materials": [{"name": "fixture"}],
    }


def rigged_document() -> dict:
    document = static_document()
    document["skins"] = [{"joints": [0]}]
    document["animations"] = [{"name": "Idle"}, {"name": "Walk"}]
    return document


def base_entry(asset_id: str, exported: str, source_tool: str, origin: str) -> dict:
    return {
        "id": asset_id,
        "display_name": "Fixture Asset",
        "role": "prop",
        "source_tool": source_tool,
        "provenance": {
            "origin": origin,
            "creator": "Fixture Author",
            "license": "CC0-1.0",
            "source_url": None,
            "notes": "",
        },
        "capabilities": {"rigged": False, "skinned": False, "animated": False, "animation_clips": []},
        "source_file": None,
        "exported_file": exported,
        "format": "glb",
        "status": "exported",
        "coordinate_system": {"source_up_axis": "Z", "export_up_axis": "Y", "forward_axis": "-Z", "units": "meters"},
        "transform": {"scale": 1.0, "rotation_degrees": [0, 0, 0], "position": [0, 0, 0]},
        "expected": {"meshes_min": 1, "materials_min": 1},
        "integrity": {"sha256": None, "file_size_bytes": None},
        "runtime_test": {
            "threejs_version": None,
            "loader": "GLTFLoader",
            "status": "not-tested",
            "test_scene": None,
            "rig_verified": False,
            "skinned_mesh_verified": False,
            "animations_verified": False,
            "notes": "",
        },
        "notes": "",
    }


class AssetValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name) / "project"
        (self.project / "production").mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_manifest(self, entries: list[dict]) -> None:
        manifest = {"schema_version": 2, "project_id": "fixture", "assets": entries}
        (self.project / "production" / "asset-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def run_validator(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(TOOL), str(self.project)],
            capture_output=True, text=True, cwd=ROOT,
        )

    def test_static_sculta_asset_requires_source_file(self) -> None:
        exported = "assets/prop/exports/prop.glb"
        build_glb(self.project / exported, static_document())
        entry = base_entry("hero-prop", exported, "Sculta", "sculta-generated")
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("source_file", result.stdout)

        source = self.project / "assets" / "prop" / "source" / "prop.sculta"
        source.parent.mkdir(parents=True)
        source.write_text("sculta source\n", encoding="utf-8")
        entry["source_file"] = "assets/prop/source/prop.sculta"
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_sculta_rigged_claim_is_rejected(self) -> None:
        exported = "assets/hero/exports/hero.glb"
        build_glb(self.project / exported, rigged_document())
        source = self.project / "assets" / "hero" / "source" / "hero.sculta"
        source.parent.mkdir(parents=True)
        source.write_text("sculta source\n", encoding="utf-8")
        entry = base_entry("hero-character", exported, "Sculta", "sculta-generated")
        entry["role"] = "character"
        entry["source_file"] = "assets/hero/source/hero.sculta"
        entry["capabilities"] = {"rigged": True, "skinned": True, "animated": True, "animation_clips": ["Walk"]}
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("static geometry only", result.stdout)

    def test_external_rigged_asset_and_clip_checks(self) -> None:
        exported = "assets/hero/exports/hero.glb"
        build_glb(self.project / exported, rigged_document())
        entry = base_entry("hero-character", exported, "External rigging workflow", "external-import")
        entry["role"] = "character"
        entry["capabilities"] = {"rigged": True, "skinned": True, "animated": True, "animation_clips": ["Idle", "Walk"]}
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)

        entry["capabilities"]["animation_clips"] = ["Walk", "Missing"]
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing", result.stdout)

        entry["capabilities"]["animation_clips"] = ["Idle", "Walk"]
        entry["status"] = "import-tested"
        entry["runtime_test"].update({
            "threejs_version": "0.171.0",
            "status": "passed",
            "test_scene": "src/remotion/RiggedCharacterScene.tsx",
        })
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("rig_verified", result.stdout)

        entry["runtime_test"].update({
            "rig_verified": True,
            "skinned_mesh_verified": True,
            "animations_verified": True,
        })
        self.write_manifest([entry])
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
