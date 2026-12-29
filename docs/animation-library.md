# Reusable animation and camera library

The animation starter is copied into each generated project's src/animation/ folder. It is designed around the repository's preferred visual language: 2D stick figures staged inside a 3D world.

## Character motion

The package exposes a stable JointPose contract, a procedural StickFigure reference rig, and six clips:

| Clip | Purpose | Playback |
|---|---|---|
| idle | breathing/weight shift | looping |
| walk | alternating arm and leg cycle | looping |
| run | faster stride and bounce | looping |
| wave | greeting gesture | one-shot |
| point | pointing gesture | one-shot |
| react | surprised reaction | one-shot |

Use sampleClip(MOTION_LIBRARY.walk, frame, fps). Every sample is calculated from the absolute composition frame. It does not depend on the previous frame being rendered. The root joint is a translation offset [x,y,z]; all other joint tuples are Euler rotations in radians.

The clip expression drives a simple procedural eye, mouth and eyebrow layer through the StickFigure expression prop. It is not a full facial rig and does not implement blinking or lip-sync.

## Camera movement

camera.ts provides sampleCameraMove() and initial reusable moves: pushIn, panLeft and craneUp. It returns position, target and FOV for an absolute frame. Apply those values to the actual Three.js camera from the Remotion frame. The shot plan remains the authority for when a move starts and ends.

## Transitions and ownership

Use sampleTransition() for pose blends at an explicit transition start frame. The transition helper blends joint values; it does not automatically blend expression geometry or root travel paths.

One system owns each animated property:
- pose sampler: character local joints;
- shot/blocking layer: character world-space travel;
- camera sampler or GSAP: camera transforms, never both simultaneously;
- Remotion: composition frame and render schedule.

GSAP can orchestrate shot timing and camera choreography, but do not let GSAP and the pose sampler animate the same joint properties. If using GSAP, construct a seekable timeline and set its absolute time for each Remotion frame. Never advance it by accumulated delta.

## Adding clips

1. Describe anticipation, action, follow-through and settle.
2. Add a unique ID and explicit duration/loop behavior.
3. Keyframe required joints with ordered frame values inside duration.
4. Check the first, middle, last and loop-boundary frames.
5. Preview in the actual Remotion environment and inspect foot contact, intersections, silhouette and timing.
6. Mark runtime-tested only after actual render evidence and visual inspection.

## Validation

Run from the repository root:

~~~bash
python tools/validate_animation_library.py projects/<project-id>
~~~

The validator checks the starter files and deterministic-source contract. It does not execute TypeScript, load React Three Fiber, test a character rig, or prove visual quality. Those checks require the actual runtime.
