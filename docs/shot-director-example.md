# Shot Director Example Handoff

This is a practical example of how the workflow adapter should use the separately installed Shot Director skill. It is **not** a claim that Shot Director accepts a particular slash command, Python class, or JSON schema. Discover the installed skill and follow its real instructions first.

## Example scene

A simple 8-second scene:

> A small stickman walks through a quiet 3D city street, notices a glowing object on the ground, stops, and slowly looks down at it.

Scene setup available to the director:
- Character ID: `stickman_main`
- Scene ID: `city_street_01`
- Character starts near the center of the street.
- Glowing object is on the ground a short distance in front of the character.
- Style: minimal 2D stickman character inside a cinematic 3D environment.
- Output: 16:9, 30 FPS, 8 seconds.
- Camera should keep the character and glowing object readable.

## Example brief to send

The agent should adapt this text to the actual input fields and invocation method documented by the installed Shot Director skill:

> Direct this 8-second animated scene as a cinematographer. Create a concise shot plan that communicates the character's discovery clearly. For each shot, specify its narrative purpose, shot size, camera angle, composition, subject placement, camera movement, duration, and transition. Keep both the stickman and glowing object readable when the action requires it. Preserve screen direction and eyeline continuity. Prefer simple, achievable camera moves. Return the plan in your documented structured output format and list any assumptions. Do not model assets or write animation code.

## Illustrative shot plan

This table is a human-readable example of the kind of direction the workflow needs. It is not a prescribed output schema for the external skill.

| Shot ID | Time | Purpose | Framing and angle | Camera direction |
|---|---:|---|---|---|
| `S01_SHOT_01` | 0-3s | Establish the street and character | Wide, eye-level | Gentle dolly-in |
| `S01_SHOT_02` | 3-5s | Reveal the glowing object | Medium-wide, slightly lower angle | Slow tilt down while keeping character context |
| `S01_SHOT_03` | 5-8s | Show the character's reaction | Medium, eye-level | Subtle push-in toward character |

The actual director may recommend a different shot count or approach. The agent should evaluate the result against the story and scene constraints, not force this table onto every scene.

## Convert the approved direction to Three.js

After approval, the agent inspects the actual Three.js scene and camera rig, then maps each direction to the available implementation:

- **Wide shot:** position the camera to include the character and enough environment to establish location.
- **Dolly-in:** animate the camera rig's position toward the approved endpoint.
- **Tilt down:** animate the camera rig or look target so the glowing object enters the composition.
- **Medium reaction shot:** reframe around the character while retaining the established screen direction.
- **Shot timing:** align camera animation with the shared GSAP timeline and the scene's frame/time range.
- **Transition:** use the approved cut or transition at the corresponding Remotion composition boundary.

Do not use arbitrary coordinates from this example. Derive positions and targets from the real scene layout and character/object transforms.

## Example implementation intent

Pseudocode only. Adapt it to the project's actual camera rig, Three.js version, and GSAP setup:

```js
// Illustrative intent, not drop-in project code.
const shotTimeline = gsap.timeline();

// The agent must derive these endpoints from the real scene.
shotTimeline.to(cameraRig.position, {
  x: computedWideEnd.x,
  y: computedWideEnd.y,
  z: computedWideEnd.z,
  duration: 3,
  ease: "power2.inOut"
});

// A later shot can animate the camera target or rig to reveal the prop.
// Use the project's real camera abstraction and target implementation.
```

## Validation

Before marking the handoff complete:

- [ ] The external Shot Director skill was discovered and its instructions were read.
- [ ] Its actual invocation method was used.
- [ ] The real returned output was preserved.
- [ ] Every shot has a stable ID and timing.
- [ ] The approved camera plan was implemented using the actual scene API.
- [ ] The character and required props remain visible.
- [ ] Eyelines and screen direction remain consistent.
- [ ] Preview frames were rendered and inspected.
- [ ] Any mismatch between the director's output and the scene was documented.
