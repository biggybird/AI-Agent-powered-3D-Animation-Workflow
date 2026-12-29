# Deterministic GSAP + Three.js + Remotion integration

## Purpose

The runtime includes GSAP as a pinned dependency and demonstrates a real GSAP timeline controlling a Three.js object inside a Remotion composition.

## Frame-seeking contract

Final renders must be a function of the requested Remotion frame, not elapsed wall-clock time.

The integration follows this contract:

1. Create a GSAP timeline with `paused: true`.
2. Animate plain state objects or explicitly managed Three.js objects.
3. Convert the current Remotion frame to timeline progress using `frame / (fps * durationSeconds)`.
4. Seek with `timeline.totalProgress(progress, false)` on every render.
5. Never call `timeline.play()`, `resume()`, `ticker`, or use elapsed wall-clock time to advance final-render animation.
6. Kill the timeline during component cleanup.

This makes seeking non-linear and rendering frames out of order safe: frame 90 is derived from the absolute progress value, not from whether frames 1–89 were previously rendered.

## Example

See `templates/remotion-three/GsapTimelineScene.tsx`. It animates a geometric object across the scene, rotates it, and scales it over four seconds. The timeline is paused and sampled from `useCurrentFrame()` and `useVideoConfig()`.

## When to use GSAP

Use GSAP for authored multi-property timelines, sequencing, easing, staggered motion, and coordinated transitions. Use direct frame-based calculations for simple procedural motion when they are clearer. Both approaches must obey the same absolute-frame contract.

## Validation

The runtime-render workflow discovers and renders `GsapTimelineIntegrationTest` twice. It samples frames from both MP4s and compares decoded frame hashes. It also verifies that sampled frames within one render differ, so a frozen timeline does not pass merely because the MP4 container is valid.

This is a technical determinism check, not an artistic-quality assessment. Human visual review is still required for composition, timing, and motion quality.
