# Deterministic Three.js to Remotion render bridge

This project uses Remotion's official @remotion/three integration. ThreeCanvas wraps React Three Fiber and synchronizes the scene with Remotion's frame clock. Animate declaratively from useCurrentFrame(); do not run an independent browser animation loop during final capture.

## Multi-format compositions

Every generated project registers three aspect-ratio compositions at both 30 and 60 FPS from the same scene component:

| Format | Composition ID | Resolution | Typical use |
|---|---|---:|---|
| Landscape | `ThreeDScene` | 1920 × 1080 | YouTube and widescreen |
| Portrait | `ThreeDScene-9x16` | 1080 × 1920 | Reels, Shorts and TikTok |
| Square | `ThreeDScene-1x1` | 1080 × 1080 | Square social posts |\n\nThe corresponding 60 FPS compositions use the suffix `-60fps` (for example, `ThreeDScene-60fps`).

The Three.js starter reads the active Remotion dimensions and adjusts horizontal subject spacing for narrower formats. This is an initial layout adaptation, not a guarantee that every custom scene is automatically reframed perfectly. Agents must inspect portrait and square previews and may need shot-specific camera/subject overrides for complex scenes.

Render the default landscape + portrait pair:

```bash
npm run render:all
```

Choose formats explicitly (square is optional):

```bash
npm run render:all -- 16:9,9:16
npm run render:all -- 9:16
npm run render:all -- 16:9,9:16,1:1\nnpm run render:all -- 16:9,9:16 --fps=60\nnpm run render:all -- 16:9 --fps=30,60
```

30 FPS outputs keep the familiar names (`final-16x9.mp4`, etc.). 60 FPS outputs add `-60fps` before the extension. For the 10-second starter demo, 30 FPS renders 300 frames and 60 FPS renders 600 frames. Duration stays 10 seconds. FPS defaults to the project's `video.fps` value (30 unless changed); the `--fps` argument overrides it and can request both rates.

The project generator records the desired set in `project.config.json`:

```bash
python tools/create_project.py --name robot-space-garden --title "Robot in the Space Garden" --formats 16:9,9:16
```

## Starter files

The project generator copies `templates/remotion-three/` into `src/remotion/`:

- `ThreeScene.tsx`: deterministic ThreeCanvas scene, dimension-aware layout and a GLTFLoader example.
- `Root.tsx`: landscape, portrait and square composition registrations.
- `index.tsx`: Remotion entry point.
- `remotion.config.ts`: local Remotion 4.x ANGLE renderer configuration.
- `tools/render_all.mjs`: sequential multi-format renderer copied into each generated project.

The scaffold does not install packages or claim the runtime is available.

## Dependencies and version alignment

The starter template currently pins Three.js `0.171.0` (r171), `@types/three` `0.171.0`, `@react-three/fiber` `9.1.2`, React/React DOM `19.0.0`, and all Remotion packages to `4.0.552`. This is the starter baseline, not a guarantee for every generated or user-owned project.

Several imported Three.js skills target r186 or r188. Treat their examples as version-specific references and adapt them to the actual installed runtime. Read `docs/threejs-version-compatibility.md` before using those skills or changing dependencies. Keep all Remotion packages on the same exact release and verify R3F/React/Three.js compatibility as a complete set. Do not silently update an existing lockfile.

## Deterministic frame model

For frame f at frame rate r, scene time is t = f / r. Every animated transform, camera, material uniform, visibility change and procedural effect must be calculated from that absolute frame/time or from a deterministic cache. The same frame must not depend on which frame was rendered before it.

Use ThreeCanvas rather than a plain R3F Canvas. A plain Canvas owns its own render loop and is not the Remotion frame-synchronized integration.

## GSAP timeline integration

GSAP is pinned in the runtime dependencies and the starter registers a `GsapTimelineIntegrationTest` composition. See `docs/gsap-remotion-integration.md` for the full contract and example.

Use a paused GSAP timeline and seek it from the absolute Remotion frame on every render. Do not advance the timeline with `play()`, `resume()`, the GSAP ticker, wall-clock time, or accumulated frame deltas during final rendering. A requested frame must be reproducible when rendered first, last, or out of order.

The runtime CI renders the GSAP composition twice, compares selected decoded frame hashes across runs, checks that animation samples change within a run, and verifies MP4 metadata. This is a technical regression test, not a visual-quality certification.

## GLB packaging

The canonical source remains in `assets/<asset-id>/exports/model.glb`. Copy the approved file to `public/assets/<asset-id>/model.glb` for Remotion static asset serving. Load it with the matching Three.js GLTFLoader and `staticFile("assets/<asset-id>/model.glb")`. Do not mark an asset approved merely because it loads; retain the asset integration visual gate.

## Validation levels

1. Static contract: expected files and frame-driven APIs exist; forbidden wall-clock/delta animation patterns are absent.
2. Composition discovery: Remotion lists all expected compositions.
3. Studio preview: ThreeCanvas and all assets load in each target aspect ratio.
4. Diagnostic render: selected frames render for landscape and portrait (and square when requested).
5. Repeatability: a second clean run produces matching frames within the declared comparison tolerance.
6. Final delivery: every requested MP4 passes technical and visual QA.

Only level 1 can be established without running the actual Remotion/Three.js environment. Record other levels as not-run until executed. For Remotion 4.x local WebGL rendering, generated config sets Chromium's OpenGL renderer to ANGLE. Direct renderMedia()/renderFrames() Node calls need `chromiumOptions: {gl: "angle"}` in their options; Node APIs do not read the config file.


## Known limitations

- Aspect-ratio adaptation is currently a basic horizontal spacing adjustment, not automatic cinematic reblocking. Complex shots need deliberate per-format camera and subject layouts.
- The starter scene is a fixed 10-second demo. Project config can record a different target duration, but the scene timeline and Remotion composition durations must also be changed to match.
- 60 FPS doubles frame count for the same duration and may increase render time, compute and output size. It does not guarantee smoother-looking motion if animation curves, assets, or timing are not designed and tested for 60 FPS.
- Static checks do not judge image quality, continuity, acting, camera composition, or audio. Preview and final outputs must be visually and audibly inspected.
- Sculta, Three.js, GSAP, and other external tool availability and asset compatibility must be verified in the actual agent environment. Repository skill files are guidance, not bundled executables.
