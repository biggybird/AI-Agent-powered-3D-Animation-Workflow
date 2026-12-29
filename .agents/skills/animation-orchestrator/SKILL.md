---
name: animation-orchestrator
description: Runs the Sculta to Three.js to Shot Director to GSAP to Remotion production pipeline for 3D cartoon videos.
---

# Animation Orchestrator

## Purpose
Coordinate the complete 3D cartoon video workflow defined in the repository root `instructions.md`. This skill is the production manager, not a replacement for specialist skills.

## Required pipeline

```text
Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → verified MP4
```

Blender and Blender Python are explicitly excluded. Do not ask the beginner to perform routine application clicks. Prefer agent-operated code and scripts.

## Before starting
1. Read root `instructions.md` and the relevant specialist skills.
2. Inspect installed tools, skills, versions, examples, and project files.
3. Confirm Sculta export compatibility with Three.js.
4. Confirm the Three.js rendering/capture route into Remotion.
5. Record verified capabilities and blockers in `production/tool-inventory.md`.
6. Never invent a command, asset format, API, or integration.

## Production sequence
1. Intake: write `production/brief.md`, assumptions, and project configuration.
2. Story: create script, storyboard, shot list, and asset manifest.
3. Character: invoke Sculta character creation and verify exported assets.
4. World: build the environment and load characters in Three.js.
5. Direction: invoke Shot Director, approve the shot plan, and translate it to Three.js cameras.
6. Animation: build GSAP timelines that control Three.js objects, supported rigs, and cameras.
7. Composition: assemble shots and audio in Remotion.
8. Preview: render a low-cost preview and inspect frames/audio.
9. Final: render and verify the MP4 and preserve editable source.
10. Report: update state, QA report, and reproduction notes.

## Supporting skills
Use the bundled `viral-animated-shorts-3d` and `blocky-story-animation` skills when their style and production methods fit the brief. Use Style Sampling, Reverse Any Video, Still-to-Film, HyperFrames and Three.js exporters only when relevant and actually available. Read their instructions first and validate their outputs.

## Coordination rules
- Parallelize only independent tasks with non-overlapping output paths.
- Keep stable IDs for characters, scenes, shots, and assets.
- Maintain a durable task graph and project state.
- Pause at configured approvals for story, character design, first preview, and final delivery.
- Do not install dependencies or overwrite user work without permission.
- If a handoff fails, stop at that boundary, explain the incompatibility, and ask before changing the pipeline.

## Outputs
A reproducible project with final MP4, editable source, reusable assets, production documents, tool inventory, QA report, and completion summary.

## Acceptance checks
- [ ] No Blender or Blender Python used.
- [ ] Sculta asset export and Three.js import were verified.
- [ ] Shot Director plan was translated into Three.js camera behavior.
- [ ] GSAP timelines were tested at representative timestamps.
- [ ] Remotion preview and final render were inspected.
- [ ] Final MP4 metadata and readability were verified.
- [ ] Editable project and reproduction notes were preserved.
