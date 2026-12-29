#!/usr/bin/env python3
"""Check the generated Three.js/Remotion bridge's static frame-determinism contract."""
from __future__ import annotations
import argparse
from pathlib import Path

REQUIRED = {
    "ThreeScene.tsx": ["ThreeCanvas", "useCurrentFrame", "useVideoConfig", "width={width}", "height={height}", "frame / fps", "GLTFLoader", "staticFile"],
    "Root.tsx": ["Composition", "durationInFrames", "fps=", "width=", "height=", "ThreeDScene-9x16", "ThreeDScene-1x1", "ThreeDScene-60fps", "ThreeDScene-9x16-60fps", "ThreeDScene-1x1-60fps"],
    "index.tsx": ["registerRoot", "RemotionRoot"],
    "remotion.config.ts": ["setChromiumOpenGlRenderer", '"angle"'],
}
FORBIDDEN = ["useFrame(", "requestAnimationFrame(", "Date.now(", "performance.now(", "Math.random(", "setInterval(", "setTimeout("]

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", default=Path("."))
    root = parser.parse_args().project / "src" / "remotion"
    errors: list[str] = []
    for filename, tokens in REQUIRED.items():
        path = root / filename
        if not path.is_file():
            errors.append(f"missing required bridge file: {path}")
            continue
        content = path.read_text(encoding="utf-8")
        if filename == "Root.tsx" and 'id="' not in content:
            errors.append(f"{path}: composition id is missing")
        for token in tokens:
            if token not in content:
                errors.append(f"{path}: missing required contract token {token!r}")
        for token in FORBIDDEN:
            if token in content:
                errors.append(f"{path}: forbidden non-deterministic API {token!r}")
    renderer = parser.parse_args().project / "tools" / "render_all.mjs"
    if not renderer.is_file():
        errors.append(f"missing multi-format renderer: {renderer}")
    else:
        renderer_content = renderer.read_text(encoding="utf-8")
        for token in ["16:9", "9:16", "1:1", "output_formats", "renders/final", "--fps=", "60"]:
            if token not in renderer_content:
                errors.append(f"{renderer}: missing multi-format contract token {token!r}")
    if errors:
        print("Render bridge validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Render bridge static contract PASSED. Runtime rendering is not tested by this command.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
