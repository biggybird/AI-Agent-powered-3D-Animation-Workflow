# Deterministic Three.js to Remotion render bridge

This project uses Remotion's official @remotion/three integration. Its ThreeCanvas wraps React Three Fiber and synchronizes the scene with Remotion's frame clock. Animate declaratively from useCurrentFrame(); do not run an independent browser animation loop during final capture.

## Starter files

The project generator copies templates/remotion-three/ into src/remotion/:

- ThreeScene.tsx: deterministic ThreeCanvas scene and a GLTFLoader example.
- Root.tsx: explicit composition registration with width, height, FPS and duration.
- index.tsx: Remotion entry point.
- remotion.config.ts: local Remotion 4.x ANGLE renderer configuration.

The scaffold does not install packages or claim the runtime is available.

## Dependencies and version alignment

The project needs remotion, @remotion/cli, @remotion/three, three, @react-three/fiber, React and React DOM. Choose compatible versions from the actual project environment. Keep all Remotion packages on the same exact release and verify R3F/React/Three.js compatibility. Do not invent a version pin or silently update an existing lockfile.

## Deterministic frame model

For frame f at frame rate r, scene time is t = f / r. Every animated transform, camera, material uniform, visibility change and procedural effect must be calculated from that absolute frame/time or from a deterministic cache. The same frame must not depend on which frame was rendered before it.

Use ThreeCanvas rather than a plain R3F Canvas. A plain Canvas owns its own render loop and is not the Remotion frame-synchronized integration.

## GLB packaging

The canonical source remains in assets/<asset-id>/exports/model.glb. Copy the approved file to public/assets/<asset-id>/model.glb for Remotion static asset serving. Load it with the matching Three.js GLTFLoader and staticFile("assets/<asset-id>/model.glb"). Do not mark an asset approved merely because it loads; retain the asset integration visual gate.

## Commands

After dependency installation is approved:

~~~bash
npx remotion compositions src/remotion/index.tsx
npx remotion studio src/remotion/index.tsx
npx remotion render src/remotion/index.tsx ThreeDScene renders/preview/diagnostic-frames --frames=0,30,60,90 --image-format=png
~~~

Render the full composition only after preview review and the configured approval checkpoint. For Remotion 4.x local WebGL rendering, generated config sets Chromium's OpenGL renderer to ANGLE. Direct renderMedia()/renderFrames() Node calls need chromiumOptions: {gl: "angle"} in API options; Node APIs do not read the config file.

## Validation levels

1. Static contract: expected files and frame-driven APIs exist; forbidden wall-clock/delta animation patterns are absent.
2. Composition discovery: Remotion lists the expected composition.
3. Studio preview: ThreeCanvas and all assets load.
4. Diagnostic render: selected frames render.
5. Repeatability: a second clean run produces matching frames within the declared comparison tolerance.
6. Final delivery: complete MP4 passes technical and visual QA.

Only level 1 can be established without running the actual Remotion/Three.js environment. Record other levels as not-run until executed.
