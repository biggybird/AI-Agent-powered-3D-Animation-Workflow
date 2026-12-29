---
name: animation
description: Animates Three.js characters, props, and cameras with GSAP timelines.
---

# GSAP + Three.js Animation

## Purpose
Create reusable, synchronized animation timelines for the Three.js scenes.

## Inputs
Three.js scene objects, supported character rig interfaces, approved shot list, timing notes, and project configuration.

## Procedure
1. Inspect the installed GSAP version and Three.js project conventions.
2. Inspect character assets and confirm which transforms, bones, morph targets, or controls can actually be animated.
3. Build one timeline per shot or clearly scoped sequence.
4. Animate supported character controls, props, and cameras with GSAP.
5. Coordinate multiple timelines against the shot's duration and Remotion frame timeline.
6. Use deliberate easing, readable poses, anticipation, follow-through, and secondary motion where appropriate.
7. Keep timelines deterministic and seekable by time or frame. Avoid uncontrolled wall-clock animation.
8. Create reusable action functions and timeline templates.
9. Test start, middle, end, and transition timestamps.
10. Check drift, intersections, snapping, timing, and continuity.

Do not assume every Sculta asset has a rig or that GSAP can control a feature until verified.

## Outputs
GSAP timeline source, reusable animation functions, rig-control notes, timing metadata, and preview captures.

## Acceptance checks
- [ ] Timelines control the intended Three.js objects.
- [ ] Supported character rig controls work.
- [ ] Timeline progress is deterministic and seekable.
- [ ] Representative timestamps have been inspected.
- [ ] Motion matches the shot plan and preserves character identity.
