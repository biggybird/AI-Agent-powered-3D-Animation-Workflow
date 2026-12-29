---
name: shot-direction
description: Discovers and delegates to the user's installed Shot Director skill, then translates its approved shot plan into Three.js camera behavior.
---

# Shot Direction with the External Shot Director

## Important distinction

This repository's `shot-direction` skill is a **workflow adapter**. It does not contain, replace, or pretend to be the external **Shot Director** skill/tool. The external skill must already be installed in the agent environment.

Never tell the user that Shot Director is available just because this adapter exists in the repository.

## Purpose

Use the actual installed Shot Director skill to plan cinematic shots, then implement its approved direction in the project's Three.js scene.

## Discovery and invocation

1. Inspect the agent's installed skills/tools using the agent platform's documented discovery mechanism.
2. Search for the exact installed skill named `Shot Director` or a clearly equivalent shot/camera direction skill.
3. Read its complete instructions and any referenced examples before invoking it.
4. Identify its real invocation method, required input fields, output format, and limitations. Do not invent a slash command, Python API, class name, or JSON schema.
5. Invoke it through the exact mechanism documented by the installed skill. Supply the approved script/storyboard, scene context, character positions, style, duration, and aspect ratio.
6. Save the external skill's raw output under `production/shot-direction/source-output/` when practical. Normalize it into `production/shot-list.md` without discarding useful direction.
7. If the skill is missing, stop at this stage and report that the external dependency is unavailable. Do not silently pretend this repository adapter can perform its job.

## Inputs

- Approved script and storyboard
- Scene and character descriptions
- Character/object positions or a scene preview
- Visual style and tone
- Target aspect ratio, FPS, and shot/scene duration
- Any camera or continuity constraints

## Direction brief to give Shot Director

Adapt this brief to the external skill's actual input format. Do not assume it accepts this exact text or schema.

> Act as the cinematographer for this animated scene. Break the scene into clear shots. For every shot, state its narrative purpose, shot size, camera angle, composition, subject placement, camera movement, approximate duration, and transition. Keep the main action readable. Preserve eyelines, screen direction, and continuity between adjacent shots. Return a structured shot plan and explain any assumptions. Do not create or modify 3D assets.

## Translate direction into Three.js

For every approved shot, map the external result to the actual scene implementation:

| Direction from Shot Director | Three.js implementation |
|---|---|
| Shot ID and duration | Stable shot ID and timeline range |
| Shot size / framing | Camera distance, focal length or FOV, and subject composition |
| Camera angle | Camera position relative to the subject |
| Look-at target | `camera.lookAt()` or the project's camera rig target |
| Dolly / push / pull | Animate camera position or rig along a path |
| Pan / tilt | Animate camera rig rotation or target |
| Tracking / follow | Update camera rig from the subject transform |
| Subject placement | Character blocking and camera composition |
| Transition | Shot boundary and Remotion transition/composition |
| Eyeline / screen direction | Character orientation and consistent camera axis |

Use the project's existing camera abstraction if one exists. Inspect the scene code and installed Three.js version before choosing APIs. Do not paste generic camera code that conflicts with the project architecture.

## Example handoff

Example only: the external skill may return different field names or a different format. First inspect and preserve its real output.

- Shot: `S01_SHOT_01`
- Purpose: introduce the character and the environment
- Framing: wide shot
- Angle: eye-level
- Movement: slow dolly-in
- Subject: character near frame center, environment visible
- Duration: 3 seconds
- Transition: cut to medium shot

Implementation intent: place the camera far enough back to show the environment, aim it at the character's upper-body target, and animate a gentle forward camera move over the shot's timeline. The agent must calculate positions from the real scene layout and verify the result in a preview frame.

## Procedure

1. Assign stable scene and shot IDs.
2. Invoke the installed Shot Director using its documented interface.
3. Check that important actions, expressions, and props remain visible.
4. Preserve eyelines, screen direction, and continuity across adjacent shots.
5. Present the shot plan at the configured approval checkpoint.
6. Translate the approved plan into Three.js camera position, target, field of view, movement, and timing.
7. Save the normalized shot plan in `production/shot-list.md` and camera implementation in the scene source.
8. Render representative frames and revise unclear compositions.

## Outputs

- External Shot Director source output (when available)
- Normalized shot list
- Camera direction notes
- Three.js camera implementation
- Continuity notes

## Failure handling

- If Shot Director is not installed, report the missing dependency and ask whether the user wants to install it or approve a documented manual fallback.
- If its output cannot be mapped to the scene, preserve the raw output, explain the mismatch, and ask before changing tools or inventing an adapter.
- If a shot direction conflicts with scene geometry or character capabilities, explain the issue and propose a revision for approval.

## Acceptance checks

- [ ] External Shot Director was actually discovered and its instructions were read.
- [ ] Its real invocation method and output contract were followed.
- [ ] Raw output was preserved when practical.
- [ ] Each shot has a purpose and defined framing.
- [ ] Camera movements are implemented in Three.js.
- [ ] Screen direction and eyelines are consistent.
- [ ] Important action remains readable in preview frames.
