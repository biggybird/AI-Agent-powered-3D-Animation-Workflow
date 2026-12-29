---
name: animation-library
description: Authors reusable deterministic character motion clips and rig mappings for Three.js and Remotion, especially 2D stick figures staged in 3D worlds.
---

# Reusable character animation library

## Inputs
Read the approved character rig map, performance direction beats, shot timing and project FPS. Verify actual joint names and axes before applying a clip.

## Workflow
1. Break the action into anticipation, main action, follow-through and settle.
2. Add or select a clip in src/animation/clips.ts.
3. Use the stable JointName/JointPose contract. Angles are radians and keyframes use frames.
4. Sample from absolute composition frame with sampleClip(); never add per-frame deltas.
5. Blend poses at explicit transition boundaries. Do not let two systems write the same property.
6. Use StickFigure for the supplied procedural rig. For custom GLB rigs, write a mapping adapter for actual bone names and axes.
7. Derive root travel from shot blocking, not hidden cumulative movement inside a looping walk cycle.
8. Pass the sampled expression into StickFigure for its simple procedural eyes, mouth and eyebrow layer. Do not claim detailed facial animation or lip-sync.

## Camera moves
Use camera.ts for reusable frame-sampled camera moves. The shot plan determines start/end frames. Choose one owner for camera transforms: either the camera sampler or a seeked GSAP timeline, never both.

## Clip acceptance
- Unique ID, duration, loop/one-shot mode and expression cue exist.
- Keyframes are ordered and within duration.
- First, middle, last and loop-boundary frames are inspected.
- Looping clips meet continuously; one-shot clips hold terminal poses.
- No wall-clock time, random values or accumulated delta state.
- Preview in target Remotion environment and inspect foot contact, limb intersections, pose clarity and timing.

## Ownership and limitations
One animation system owns each transform at a time. GSAP may orchestrate shot-level timing and camera choreography, but cannot animate the same joint properties as the pose sampler. This library is not a physics engine, retargeter or automatic rig detector. Runtime-tested status requires actual rendering and visual inspection.
