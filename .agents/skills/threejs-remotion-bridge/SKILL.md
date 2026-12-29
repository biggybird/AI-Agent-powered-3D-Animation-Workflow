---
name: threejs-remotion-bridge
description: Integrates deterministic Three.js scenes into Remotion using ThreeCanvas, frame-driven animation, GLTFLoader asset paths, and repeatable preview-render checks.
---

# Three.js to Remotion render bridge

## Purpose

Provide a deterministic, inspectable route from a Three.js scene to Remotion frames and the final video composition. This skill owns scene-rendering integration, not story editing, character rig authoring or final creative QA.

## Required source references

- Read the local threejs-scene-composition skill for scene structure and deterministic scene state.
- Read remotion-best-practices, remotion-create and remotion-render for the installed Remotion version.
- Use @remotion/three and its ThreeCanvas API. ThreeCanvas synchronizes the scene with Remotion's current frame and supports declarative frame-based animation.
- Read docs/render-bridge.md and adapt templates/remotion-three/ rather than inventing a custom canvas loop.

## Runtime setup

1. Read `docs/threejs-version-compatibility.md`. The repository starter currently pins Three.js r171, while several imported Three.js skills target r186 or r188; skill examples are not automatically compatible with the starter.
2. Inspect the project's package manager, lockfile and installed Remotion/React/Three.js versions.
2. Confirm remotion, @remotion/cli and @remotion/three are on the same exact Remotion release.
3. Confirm the installed @react-three/fiber major is compatible with the selected React and Three.js versions.
4. Do not install or update packages without project-owner permission.
5. For local Remotion 4.x WebGL rendering, configure ANGLE in remotion.config.ts. Direct Node rendering APIs need chromiumOptions.gl = "angle"; the config file is not read by those APIs.

## Scene integration

1. Register a stable composition ID with explicit width, height, FPS and duration.
2. Render the Three.js scene inside ThreeCanvas from @remotion/three; do not use a plain R3F Canvas for Remotion frame capture.
3. Use useCurrentFrame() and useVideoConfig() to derive every animated property from absolute frame and FPS.
4. Use declarative JSX transforms/material properties for character, prop, light and camera state.
5. For GLB, use the matching Three.js GLTFLoader. Place approved assets under the Remotion public asset root and resolve paths with staticFile().
6. Keep source GLBs and asset-manifest records intact; copying into public is runtime packaging, not a new source asset.
7. Avoid useFrame(), requestAnimationFrame(), Date.now(), performance.now(), unseeded randomness and cumulative delta state for final animation.
8. Bake required simulations or define a pure state function of frame.

## Rendering workflow

1. Verify the composition is discoverable with the Remotion CLI.
2. Open Studio and confirm the canvas renders without WebGL or asset errors.
3. Render selected diagnostic frames.
4. Render the same frames again in a clean run and compare outputs. Explain non-deterministic differences.
5. Inspect representative frames for scene visibility, GLB orientation/scale, materials, lighting, clipping, character continuity and camera framing.
6. Render the full MP4 only after preview acceptance and explicit render approval.
7. Inspect final file existence, readability, dimensions, FPS, duration/frame count and audio streams.

## Evidence and status

Record exact versions, composition ID, entry point, commands, renderer backend, test frame numbers, output paths and results in production/render-bridge-report.md.

The bridge may be marked runtime-tested only after a real Remotion render and inspected frame outputs. A passing static validator or generated scaffold is not runtime evidence.

## Boundaries

- This skill does not claim Remotion or GPU/WebGL is installed.
- It does not install dependencies, select paid services or render final media without permission.
- It does not replace asset-integration approval.
- It does not make a preview equivalent to final MP4 QA.
