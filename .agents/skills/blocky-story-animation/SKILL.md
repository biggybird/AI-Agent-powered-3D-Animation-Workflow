---
name: blocky-story-animation
description: Adapt the supplied blocky/Roblox-style story-video workflow's strongest production ideas to this repository's Sculta, Three.js, GSAP and Remotion pipeline. Use for blocky toy characters, narrated story shorts, expressive faces, character sheets, storyboard gates, crowds, sound design and measured QA.
---

# Blocky Story Animation Adapter

This is a **style and production-method adapter**, not the original standalone engine and not a Roblox Studio workflow. It adapts transferable techniques from the user-supplied `blocky-3d-story-video` skill to this repository's no-Blender pipeline.

## What is worth reusing

The supplied package contains a custom Three.js renderer hosted inside Remotion, data-driven story files, character/cast sheets, word-timed gestures and expressions, procedural crowds, camera recipes, sound design, storyboard checks, quality scoring and a lessons loop.

Reuse these ideas:
- stage-by-stage approvals so expensive production does not run ahead;
- character sheets and face sheets before storyboarding;
- word- or beat-triggered expressions and gestures;
- actual ground travel, with the camera tracking the subject;
- varied shot-reverse-shot and over-the-shoulder staging instead of flat side-on layouts;
- data-driven shot definitions rather than hard-coded one-off scenes;
- previewing both the beginning and end of shots with movement;
- separate sound-design planning and audio QA;
- measured quality reports and durable lessons between videos.

## Do not import its engine assumptions blindly

The supplied package has its own bespoke Three.js + Remotion engine, scene catalogue, character schema, set IDs, camera recipes and render scripts. Those are not drop-in components for this repository.

- Do not copy its story engine or scripts into the main pipeline without a compatibility review.
- Do not assume its character schema, camera schema, units, sets, effects or clip names match this project's Three.js scene.
- Do not use Roblox Studio, Roblox plugins or Roblox-only runtime APIs.
- Do not import its bundled audio files unless their license and attribution are verified for the intended use.
- Do not copy its reference stories, character designs or sample scripts. Create original material.

## Adapted production stages

1. **Story gate:** draft titles, premise, short script, beats and intended emotional turns. Wait for approval.
2. **Cast gate:** define stable character IDs, silhouette, proportions, palette, face language and accessories. Render a character sheet from the actual project renderer. Wait for approval.
3. **Beat and storyboard gate:** create a beat table and one representative frame per shot. For shots involving travel, tracking or major staging changes, inspect an early and late frame, not just the poster frame.
4. **Animation data:** store actors, positions, actions, expressions, props, camera keys and sound cues in project-owned JSON/TypeScript data. Validate schemas before rendering.
5. **Performance:** trigger gestures and expression changes on dialogue words or story beats. Keep automatic blink/talk behavior optional and driven by frame time. Walking must move the character across the ground, not merely cycle the legs in place.
6. **Camera and staging:** use Shot Director's approved plan. Keep geography and screen direction consistent. Prefer OTS, close-ups and readable two-shots when dialogue needs spatial depth.
7. **Audio:** map narration, music and sound effects to beats. Check timing, levels, clipping and rights. Ask before downloading external sound assets or using paid voice services.
8. **QA and learning:** inspect a contact sheet and selected full-resolution frames, verify motion and continuity, probe the MP4, and record concrete fixes for the next production.

## Character style options

The adapter may be used for blocky toy-like characters, but the repository's default can remain 2D stickmen in a 3D world. Choose the character representation per brief:
- **2D stickman:** SVG/Canvas2D rig anchored to a Three.js world position, plus contact shadow.
- **Blocky 2D-faced avatar:** simple geometric body parts with a separately animated face layer.
- **Fully 3D character:** only when the rigging and animation pipeline has been verified.

Do not silently change a stickman brief into a Roblox-like avatar.

## Data contract suggestion

Use project-owned data with explicit units and frame-based timing. A shot should identify:
- stable shot ID, start/end frame and story beat;
- set/environment ID;
- actors with stable character IDs, world positions and facing;
- actions with start frame, duration and target/path;
- expression keys and optional talk/blink ranges;
- camera position/target/FOV keys;
- props and effects;
- audio cues and transition.

The schema must be defined and validated by this repository. Treat the fields above as a design checklist, not a claim that the supplied package's schema is compatible.

## Acceptance checks

- [ ] Character identity is stable across shots.
- [ ] Expressions and gestures change on meaningful beats.
- [ ] Walking includes world-space travel and matching camera motion where required.
- [ ] Staging is readable and screen direction is consistent.
- [ ] Early and late frames of moving shots have been inspected.
- [ ] Sound cues are intentional, rights-aware and synchronized.
- [ ] Final render is probed and visually reviewed.
- [ ] Lessons are recorded without copying sample stories or designs.
