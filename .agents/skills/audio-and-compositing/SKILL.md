---
name: audio-and-compositing
description: Uses Remotion to compose Three.js animation shots, audio, titles, and final MP4 output.
---

# Remotion Video Production

## Purpose
Assemble the animation into a complete video and render the final MP4 using Remotion.

## Inputs
Three.js scene/shot implementation, GSAP timelines, shot order and durations, audio assets, project configuration, and installed Remotion documentation.

## Procedure
1. Inspect the installed Remotion version, project structure, renderer, and available Three.js integration approach.
2. Verify that the scene can be rendered deterministically at requested frame numbers.
3. Build or update the Remotion composition with configured width, height, FPS, and duration.
4. Integrate each shot using a tested Remotion-compatible Three.js rendering approach.
5. Assemble shots in approved order with transitions, titles, captions, and overlays as required.
6. Add voiceover, music, and sound effects when available and permitted. Record provenance and licensing.
7. Synchronize GSAP timeline progress to Remotion frame/time rather than uncontrolled real-time playback.
8. Render a low-resolution or short preview first.
9. Inspect representative frames, transitions, duration, and audio synchronization.
10. Render the final MP4 and verify that it opens and matches configured media properties.

Do not assume Three.js and Remotion integration works automatically. Test a minimal composition before full production.

## Outputs
Remotion project source, composition, preview render, final MP4, audio mix, and render metadata.

## Acceptance checks
- [ ] Three.js content renders correctly through the verified Remotion integration.
- [ ] Output dimensions, FPS, and duration match configuration.
- [ ] Shot order and transitions are correct.
- [ ] Audio is synchronized when present.
- [ ] Final MP4 is readable and verified.
- [ ] Editable source and reproduction notes are preserved.
