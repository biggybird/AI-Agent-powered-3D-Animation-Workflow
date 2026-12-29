---
name: viral-animated-shorts-3d
description: Analyze permitted short-form animation references and build original 2D-character-in-3D-world shorts using Three.js and Remotion with measurable visual QA.
---

# Viral Animated Shorts 3D

Turn permitted reference material into a measurable style guide, an original script, a Three.js + Remotion build and a visual audit loop. Use this skill for short-form 2D characters inside 3D environments.

## When to use

- Analyzing user-provided or properly licensed reference shorts for pacing, cuts, camera motion and broad visual traits.
- Developing a strong opening hook, escalation, pivot and payoff.
- Building 2D characters inside 3D environments with Three.js and Remotion.
- Auditing lighting, ink outlines, shadows, depth, character proportions and camera movement.

## Workflow

1. **Measure permitted references**
   - Use user-provided or properly licensed reference clips. Do not bypass platform restrictions or download content without permission.
   - Generate contact sheets and measure cut frequency, brightness, contrast, saturation and frame-to-frame motion.
   - Summarize broad style traits. Do not copy scripts, characters, designs, shot sequences or distinctive protected expression.

2. **Write an original short**
   - Start with a clear one-sentence hook and avoid a slow introduction.
   - Build escalation, a pivot into the explanation and a satisfying payoff.
   - Check the user's existing topics to avoid accidental repetition.
   - Fact-check factual claims before writing narration.

3. **Prototype the 3D + 2D scene**
   - Build the environment in Three.js with procedural or licensed 3D assets.
   - Keep the 2D character rig separate and anchor it to the 3D world.
   - Ensure the character has a contact shadow and consistent proportions, stroke and palette.
   - Render deterministically with Remotion.
   - Inspect stills before a full render for camera occlusion, clipped props, outline loss and color shifts.

4. **Run a visual audit**
   - Compare output to the approved style guide, not by copying a reference frame.
   - Audit separate dimensions: line quality, color/shadows, textures, depth/blur, character proportions, camera motion, pacing and audio.
   - Give parallel agents non-overlapping file ownership. Never let agents concurrently overwrite the same files.

5. **Re-measure and ship**
   - Re-check edge/outline consistency, shadow hue, camera glide, proportions and timing.
   - Re-render only shots that fail the review.
   - Preserve the source, shot plan, measurements and QA report.

## Gotchas

- Pair visual inspection with measurements; subjective feedback alone can miss slow camera moves and contrast drift.
- Keep blur and ink/outline passes ordered and test each stage independently.
- Confirm narration language and source audio before transcription.
- Never claim a reference match or quality score unless the relevant frames were actually rendered and inspected.
- Record uncertainties and avoid inventing numerical thresholds where none were established.

## Pipeline handoff

Use this skill alongside:
- `.agents/skills/shot-director/SKILL.md` for camera planning.
- `.agents/skills/3d-cartoon-video-workflow/SKILL.md` for the main Sculta → Three.js → GSAP → Remotion pipeline.
- `.agents/skills/blocky-story-animation/SKILL.md` when expressive blocky characters, beat-timed gestures or narration-led story staging are useful.
