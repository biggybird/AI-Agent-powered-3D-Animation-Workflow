#!/usr/bin/env python3
"""Generate the repository's reproducible Glowing Orb demonstration workspace."""
from __future__ import annotations
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "glowing-orb-demo"

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projects-dir", type=Path, default=ROOT / "projects")
    parser.add_argument("--force", action="store_true", help="Only reuse an existing empty target directory")
    args = parser.parse_args()
    target_parent = args.projects_dir.resolve()
    target = target_parent / "glowing-orb-demo"
    target_parent.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable, str(ROOT / "tools" / "create_project.py"),
        "--name", "glowing-orb-demo",
        "--title", "The Glowing Orb",
        "--description", "A curious stick figure discovers a mysterious glowing orb.",
        "--style", "stickman-3d-world",
        "--duration", "10", "--fps", "30", "--width", "1920", "--height", "1080",
        "--projects-dir", str(target_parent),
    ]
    if args.force:
        command.append("--force")
    result = subprocess.run(command, check=False)
    if result.returncode:
        return result.returncode
    shutil.copy2(DEMO / "shot-list.md", target / "production" / "shot-list.md")
    shutil.copy2(DEMO / "ThreeScene.tsx", target / "src" / "remotion" / "ThreeScene.tsx")
    shutil.copy2(DEMO / "Root.tsx", target / "src" / "remotion" / "Root.tsx")
    shutil.copy2(DEMO / "README.md", target / "DEMO.md")
    print(f"Installed demo composition into: {target}")
    print("No runtime packages were installed and no video was rendered.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
