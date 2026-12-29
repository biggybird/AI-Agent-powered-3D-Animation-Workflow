# Reusable animation library

The starter targets the project's visual language: 2D stick figures staged inside a 3D world. It is a portable React Three Fiber animation layer, not a particular character mesh or external animation file.

## Included clips

- idle: subtle breathing and weight shift
- walk: alternating arms and legs
- run: faster stride and stronger bounce
- wave: one-shot greeting gesture
- point: one-shot pointing gesture
- react: one-shot surprised reaction

Angles are radians. Keyframes use frame numbers. The sampler uses absolute frame values, smooth interpolation and explicit loop/once behavior. It has no wall-clock timing or cumulative delta updates.

## Remotion usage

~~~tsx
import {MOTION_LIBRARY, sampleClip, StickFigure} from "../animation";
const frame = useCurrentFrame();
const {fps} = useVideoConfig();
const motion = sampleClip(MOTION_LIBRARY.walk, frame, fps);
return <StickFigure pose={motion.pose} expression={motion.expression} />;
~~~

Call React hooks at component top level. Do not call them in helpers or conditions.

## Transition usage

~~~ts
const result = sampleTransition(MOTION_LIBRARY.idle, MOTION_LIBRARY.wave, frame, fps, 8, transitionStartFrame);
~~~

## Rig mapping

StickFigure is a lightweight procedural reference rig. Joint names are stable. A custom GLB character needs an adapter mapping JointPose values to actual bone names and axes. The expression field drives a simple procedural eye, mouth and eyebrow layer. It is a lightweight expression system, not detailed facial animation or lip sync.

## Extension rules

1. Add a unique clip with duration and loop mode.
2. Keep keyframes ordered and inside clip duration.
3. Test first, middle, last and loop-boundary frames.
4. Keep one owner per animated property. Do not run GSAP, AnimationMixer and this pose sampler against the same joint transforms.
5. Do not call a clip runtime-verified until preview-rendered and visually inspected.
