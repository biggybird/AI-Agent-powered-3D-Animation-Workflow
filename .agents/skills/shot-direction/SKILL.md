---
name: shot-direction
description: Uses the installed Shot Director skill to plan cinematic shots and translate camera direction into Three.js.
---

# Shot Direction with Shot Director

## Purpose
Plan the cinematography of each scene using the installed Shot Director skill, then implement its approved camera plan in Three.js.

## Inputs
Script, storyboard, Three.js scene layout, character profiles, style pack, target aspect ratio, and Shot Director skill instructions.

## Procedure
1. Read the installed Shot Director skill instructions and inspect its expected inputs and outputs.
2. Assign stable scene and shot IDs.
3. Use Shot Director to propose shot purpose, framing, camera angle, movement, transitions, and shot timing.
4. Check that important actions, expressions, and props remain visible.
5. Preserve eyelines, screen direction, and continuity across adjacent shots.
6. Review and approve the shot plan at the configured checkpoint.
7. Translate the plan into Three.js camera position, target, field of view, movement, and timing using the actual scene API.
8. Save the shot plan in `production/shot-list.md` and camera implementation in the scene source.
9. Render representative frames and revise unclear compositions.

## Outputs
Shot list, camera direction notes, Three.js camera implementation, and continuity notes.

## Acceptance checks
- [ ] Installed Shot Director instructions were consulted.
- [ ] Each shot has a purpose and defined framing.
- [ ] Camera movements are implemented in Three.js.
- [ ] Screen direction and eyelines are consistent.
- [ ] Important action remains readable in preview frames.
