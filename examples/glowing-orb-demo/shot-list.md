# Shot list: The Glowing Orb

Single continuous camera setup for the first deterministic pipeline demonstration.

- **Format:** 1920×1080, 30 FPS, 300 frames, 10 seconds.
- **Camera:** medium-wide, fixed frontal three-quarter view. Keep character and orb visible throughout.
- **Environment:** dark blue stage, matte floor, low pedestal, cyan emissive orb.
- **Character:** procedural white stick figure, consistent proportions and neutral base material.

| Frames | Framing/action | Performance and animation | QA focus |
|---|---|---|---|
| 0-44 | Establish character left, orb right | Idle | Silhouette, readable separation |
| 45-134 | Character approaches pedestal | Walk cycle and linear world travel | Foot contact, no floor clipping |
| 135-164 | Character stops | Surprised reaction | Pose readability |
| 165-209 | Character gestures toward orb | Point | Arm direction and orb visibility |
| 210-269 | Character faces viewer | Wave | Gesture readability |
| 270-299 | End hold | Idle | Stable final frame |

The first demo intentionally uses one camera and procedural geometry to isolate the animation/render bridge. It does not yet exercise Sculta-generated GLB import or GSAP orchestration.
