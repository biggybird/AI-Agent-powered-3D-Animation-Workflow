# Three.js + Remotion bridge

This starter composition is copied into src/remotion/ by the project generator. It is source scaffolding, not an installed runtime.

## Runtime dependencies

Install only after the project owner approves dependency installation. Required packages: remotion, @remotion/cli, @remotion/three, three, @react-three/fiber, react, react-dom, TypeScript and matching React type packages.

Use compatible versions from the actual project environment. Keep all Remotion packages on the same exact release. Do not copy arbitrary version numbers from this template.

## Asset handoff

Copy an approved self-contained GLB from assets/<asset-id>/exports/model.glb to public/assets/<asset-id>/model.glb. Keep the canonical source and asset manifest unchanged. ImportedAsset uses GLTFLoader and staticFile() to load the public copy. Inspect scale, axes, pivot, materials, textures and bounds in the actual scene.

## Deterministic frame contract

- Use Remotion useCurrentFrame() and useVideoConfig().
- Derive animation values from frame / fps.
- Use @remotion/three ThreeCanvas, not a plain React Three Fiber Canvas.
- Animate declaratively through React props and values derived from the current frame.
- Do not use useFrame(), requestAnimationFrame(), Date.now(), performance.now(), random values or cumulative delta updates for final animation.
- Bake simulations or make their state a deterministic function of frame.

The same composition frame must produce the same scene state when rendered out of order or repeated.

## Preview and render

After dependencies are installed, from the project root:

~~~bash
npx remotion compositions src/remotion/index.tsx
npx remotion studio src/remotion/index.tsx
npx remotion render src/remotion/index.tsx ThreeDScene renders/preview/diagnostic-frames --frames=0,30,60,90 --image-format=png
~~~

The last command renders selected diagnostic frames only. For a complete video, omit --frames and choose an output path under renders/final/.

For Remotion 4.x local rendering, remotion.config.ts selects the documented ANGLE OpenGL renderer. If using renderMedia()/renderFrames() directly, configure chromiumOptions.gl = "angle" in the API options; the CLI config file is not read by those APIs.

## Acceptance gate

1. Composition appears in Remotion's composition list.
2. Studio loads ThreeCanvas without WebGL errors.
3. Selected frames render successfully.
4. The same selected frames rendered in two clean runs are visually identical or have explained, measured differences.
5. GLB assets load without missing dependencies and match the asset manifest.
6. Output dimensions, FPS, frame count and MP4 readability are checked.
7. Mark the bridge runtime-tested only after an actual runtime render and frame inspection.
