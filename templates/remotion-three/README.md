# Three.js + Remotion bridge

This starter composition is copied into src/remotion/ by the project generator. It includes a pinned runtime manifest at the generated project root.

## Pinned runtime baseline

The repository's tested baseline is intentionally exact-pinned:

| Package | Version |
|---|---:|
| remotion | 4.0.552 |
| @remotion/cli | 4.0.552 |
| @remotion/three | 4.0.552 |
| react / react-dom | 19.0.0 |
| @react-three/fiber | 9.1.2 |
| three | 0.171.0 |
| TypeScript | 5.7.3 |

All Remotion packages must use the same exact release. The React Three Fiber 9 line pairs with React 19. The Three.js baseline is deliberately pinned to the conservative compatibility combination documented by Remotion, rather than following the newest Three.js release blindly. Review the package manifest and run the runtime smoke workflow before changing versions.

## Install and verify

From the generated project root:

~~~bash
npm install
npx tsc --noEmit
npx remotion compositions src/remotion/index.tsx
npx remotion studio src/remotion/index.tsx
~~~

Render a diagnostic preview:

~~~bash
npx remotion render src/remotion/index.tsx ThreeDScene renders/preview/diagnostic.mp4 --frames=0-90 --codec=h264 --concurrency=1
~~~

Render the complete composition:

~~~bash
npx remotion render src/remotion/index.tsx ThreeDScene renders/final/final.mp4 --codec=h264 --concurrency=1
~~~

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

## Acceptance gate

1. Composition appears in Remotion's composition list.
2. TypeScript compiles with the pinned dependency set.
3. Studio loads ThreeCanvas without WebGL errors.
4. Selected frames render successfully.
5. The same selected frames rendered in two clean runs are visually identical or have explained, measured differences.
6. GLB assets load without missing dependencies and match the asset manifest.
7. Output dimensions, FPS, frame count and MP4 readability are checked.
8. Mark the bridge runtime-tested only after an actual runtime render and frame inspection.

The CI runtime smoke test renders the bundled demo and probes its MP4 metadata. It does not replace a human/agent visual review of the rendered frames.
