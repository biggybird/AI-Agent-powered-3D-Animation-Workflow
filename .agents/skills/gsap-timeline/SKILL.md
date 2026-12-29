---
name: gsap-timeline
description: Official GSAP skill for timelines — gsap.timeline(), position parameter, nesting, playback. Use when sequencing animations, choreographing keyframes, or the user asks about animation sequencing, timelines, or animation order.
license: MIT
---

# GSAP Timeline

## When to Use This Skill

Apply when building multi-step animations, coordinating several tweens in sequence or parallel, or when the user asks about timelines, sequencing, or keyframe-style animation in GSAP.

**Related skills:** For single tweens and eases use **gsap-core**; for scroll-driven timelines use **gsap-scrolltrigger**; for React use **gsap-react**.

## Creating a Timeline

```javascript
const tl = gsap.timeline();
tl.to(".a", { x: 100, duration: 1 })
  .to(".b", { y: 50, duration: 0.5 })
  .to(".c", { opacity: 0, duration: 0.3 });
```

By default, tweens are appended one after another. Use the position parameter to overlap, align, or offset animations.

## Position Parameter

The position parameter controls when a tween or nested timeline starts:
- Omit it to append at the end.
- Use an absolute time such as `2` to start at two seconds.
- Use `"<"` to align with the start of the previous animation.
- Use `">"` to align with the end of the previous animation.
- Use relative offsets such as `"-=0.2"` or `"+=0.5"`.
- Use labels for meaningful story beats.

```javascript
const tl = gsap.timeline();
tl.addLabel("intro", 0)
  .to(camera.position, { z: 8, duration: 1 }, "intro")
  .to(character.position, { x: 2, duration: 0.6 }, "intro+=0.3")
  .addLabel("reveal")
  .to(character.rotation, { y: Math.PI * 2, duration: 1 }, "reveal");
```

## Defaults and Configuration

Set shared defaults on a timeline to avoid repeating values:

```javascript
const tl = gsap.timeline({
  defaults: { duration: 0.5, ease: "power2.out" }
});
tl.to(prop.position, { x: 3 })
  .to(prop.rotation, { y: Math.PI });
```

Use `repeat`, `repeatDelay`, `yoyo`, `paused`, and `onComplete` only when they fit the scene's deterministic timing requirements.

## Nesting Timelines

Build reusable sequences as timelines and add them to a master timeline:

```javascript
const walk = gsap.timeline();
walk.to(root.position, { x: 2, duration: 1 });
walk.to(root.position, { x: 4, duration: 1 });

const master = gsap.timeline();
master.add(walk, 0);
master.to(camera.position, { z: 5, duration: 2 }, 0);
```

Use nested timelines for reusable character actions, shot beats, and scene-level choreography.

## Playback and Deterministic Rendering

GSAP timelines expose controls such as `play()`, `pause()`, `resume()`, `restart()`, `reverse()`, `seek()`, `time()`, `progress()`, and `totalProgress()`.

For frame-based video rendering, do not rely on wall-clock playback. Seek the timeline to an explicit time derived from the requested frame:
```javascript
const seconds = frame / fps;
timeline.pause();
timeline.time(seconds, false);
```

When rendering arbitrary frames, ensure all animations are driven by the same absolute timeline time. Avoid uncontrolled random values, asynchronous state changes, and callbacks that mutate scene state differently depending on render order.

## Three.js Integration

GSAP can animate Three.js object properties directly:

```javascript
gsap.to(mesh.position, { x: 2, y: 1, duration: 1 });
gsap.to(mesh.rotation, { y: Math.PI, duration: 1 });
gsap.to(camera.position, { z: 7, duration: 1 });
```

Animate supported rig controls or explicit object transforms. Do not assume an asset has a skeleton or animation rig; inspect the imported asset first.

## Production Rules

- Use one named timeline per shot or reusable action, plus a master sequence when needed.
- Use labels for story beats and shot transitions.
- Keep timeline durations aligned with the shot list and Remotion composition frame ranges.
- Make timelines seekable and deterministic for frame rendering.
- Kill or dispose timelines when their scene is unloaded.
- Validate representative timestamps, including the first frame, transitions, and final frame.
