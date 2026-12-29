---
name: 3d-cartoon-video-workflow
description: Produce short 3D cartoon videos without Blender using Sculta, Three.js, Shot Director, GSAP and Remotion. Use for 2D characters in 3D worlds and code-driven cartoon production.
license: MIT
---

# 3D Cartoon Video Workflow

Preferred pipeline:

```text
Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → verified MP4
```

**Blender and Blender Python are prohibited in this project.**

## Operating rules

1. Inspect the workspace, dependencies, caches and bundled skills before starting.
2. Reuse installed tools. Do not install packages or tools without permission.
3. Do not overwrite existing project files without permission.
4. Plan shots before implementing camera animation.
5. Animate deterministically from frame/time values.
6. Preview representative frames and fix composition, continuity and timing before final rendering.
7. Verify the exported MP4 with ffprobe and inspect extracted frames.
8. Report only capabilities and checks that were actually verified.

## Stage 1: Sculta assets

Use the bundled `.agents/skills/sculta/SKILL.md` instructions. Sculta is a solid modeler, not a rigging system.

- Use it for props, environment pieces and static geometry.
- Keep source `.sculta` files, exports and previews.
- Export multi-part scenes with materials intact.
- Verify the export by loading it in Three.js.
- For a 2D stickman, use a separate SVG/Canvas2D rig anchored to the 3D world. Do not force it into a 3D mesh workflow.

## Stage 2: Three.js world

Build reusable scene modules for ground, walls, set dressing, lights, shadows, particles, props and camera rigs.

- Prefer WebGLRenderer unless a tested project requirement says otherwise.
- Use a fixed drawing buffer matching the output dimensions.
- Keep local assets; do not hotlink media at render time.
- Use stable IDs and reusable scene factories.
- A 2D character can be a crisp SVG/Canvas overlay projected from a 3D anchor, with a shadow/contact proxy in the scene.
- Verify capture requirements such as preserveDrawingBuffer and headless WebGL flags in the actual Remotion integration.

## Stage 3: Shot Director

Read the bundled `.agents/skills/shot-director/SKILL.md`. Use `.agents/skills/shot-direction/SKILL.md` as the project adapter.

Give Shot Director the approved script, storyboard, scene geography, character positions, aspect ratio and timing. Produce a shot list containing:
- shot purpose and beat;
- time in/out;
- shot size, angle and composition;
- subject blocking and screen direction;
- one main camera move with start/end framing and holds;
- sound/cut cue and continuity notes.

Open on a composed image, establish geography before action, keep one main move per shot, and plan the held beat before a reveal. Save the plan in `production/shot-list.md` and implement the approved plan as Three.js camera keyframes.

## Stage 4: GSAP + Three.js

Create one paused master GSAP timeline for the film. Seek it to the exact current time for every rendered frame. Never depend on wall-clock playback.

Drive character rig values, prop transforms, lights, camera pose and overlays from timeline state. Use labels and position parameters. Build reusable action functions such as walk, pickUp, point, recoil and surpriseJump.

For walk cycles, derive limb phase from timeline progress so any frame can be rendered independently and deterministically.

## Stage 5: Remotion

- Register the composition with the requested width, height, FPS and exact frame count.
- Drive the scene from `useCurrentFrame()` and `useVideoConfig()`.
- Do not use free-running requestAnimationFrame or Date.now() as the source of animation time.
- Handle asynchronous asset loading with Remotion's render-delay APIs.
- Add titles, captions and audio as separate layers.
- Use original or licensed audio.
- Render a small preview first, inspect key frames, then render the final MP4.

## Definition of done

- Story beats, character actions, camera framing and lighting were visually inspected.
- Character proportions, stroke, face and palette remain consistent across shots.
- The MP4 exists, plays and matches the requested duration, dimensions, FPS and codec.
- Source code, reusable assets, audio, shot plan and production notes are preserved.
- A QA report lists verified results and observed limitations.
