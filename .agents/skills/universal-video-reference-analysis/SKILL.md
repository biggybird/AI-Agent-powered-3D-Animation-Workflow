---
name: universal-video-reference-analysis
description: Analyze user-provided video files and accessible public video URLs into a timestamped, production-ready reference blueprint covering scenes, shots, camera, motion, characters, environments, lighting, editing rhythm, sound, and transferable visual principles. Use before storyboarding or style direction when a video reference is supplied. Does not promise access to every website or private/restricted video.
---

# Universal Video Reference Analysis

## Mission and boundary

Turn a video the user is allowed to provide or reference into an evidence-based production blueprint for an original animation. Analyze observable visual and audio structure, not hidden creator intent.

"Universal" means one consistent analysis workflow across supported inputs. It does **not** mean universal internet access. Never claim that every video on YouTube, Instagram, TikTok, streaming services, or the wider internet can be opened or downloaded.

Supported intake priority:

1. A video file uploaded by the user or already present in the project.
2. A direct, publicly accessible video URL that the current environment can fetch lawfully.
3. A public webpage URL only when the current browser/agent can actually access and inspect its video content.
4. A user-provided set of screenshots or extracted frames, with reduced confidence and no motion/audio claims beyond the supplied evidence.

If a link is inaccessible, private, login-gated, age-gated, region-blocked, DRM-protected, expired, or otherwise unavailable, do not bypass the restriction. Ask the user to upload a copy they have rights to use, or provide selected frames. Do not scrape authenticated sessions, evade paywalls, defeat DRM, or use undocumented platform endpoints.

## Inputs

Collect or infer:

- Source file or URL and source type.
- User's purpose: style inspiration, shot grammar, pacing, camera study, character/motion study, or technical breakdown.
- Intended output: original video, animation brief, storyboard, shot list, or visual-style guide.
- Target aspect ratio, duration, FPS, and platform if known.
- Rights status: user-owned, licensed, public-domain, permission granted, or analysis-only/uncertain.

Ask one concise question only if the purpose or intended output blocks useful analysis. Otherwise proceed with documented assumptions.

## Stage 1: Verify access and tools

1. Identify the actual input path/URL. Never invent a local path.
2. For local files, verify the file exists and can be read.
3. For URLs, use the current agent's documented browser or media-fetch capability. Confirm that the actual video stream/content is accessible; a page title or thumbnail is not proof that the video was watched.
4. Check whether `ffprobe` and `ffmpeg` are installed before using them. Do not assume they exist and do not install them without permission.
5. Record tool names and versions only when observed.
6. If only a webpage preview, transcript, metadata, or thumbnail is available, state that explicitly and limit conclusions to that evidence.

Do not use `yt-dlp`, platform downloaders, browser automation, or other fetch utilities unless they are already available, documented for the environment, permitted by the source's terms, and the user has rights to access the material. Never bypass access controls.

## Stage 2: Inspect technical properties

For an accessible local file, use installed `ffprobe` when available to inspect:

- duration and container;
- video codec, dimensions, pixel aspect ratio, frame rate and frame count when available;
- audio streams, sample rate, channel layout and duration;
- rotation/display matrix and variable-frame-rate indications.

Use observed metadata, not filename assumptions. If metadata cannot be read, mark it unknown.

For a URL, record only metadata actually exposed by the accessible page or media stream. Do not infer exact FPS, resolution, or duration from appearance.

## Stage 3: Build a representative frame sample

Use the following reproducible sampling policy when a local video and `ffmpeg` are available:

1. Extract a contact sheet or timestamped stills at a coarse interval appropriate to duration.
2. Add samples around visible cuts, major action changes, camera changes, entrances/exits, and transitions.
3. For short clips, inspect enough frames to cover the full sequence. For long videos, sample each scene and disclose the sampling interval.
4. Preserve timestamps and source order.
5. Avoid extracting every frame by default. Increase sampling density only where motion or continuity is unclear.
6. If automated scene detection is unavailable, use uniform sampling and label cut boundaries as estimated.
7. Never claim frame-by-frame review when only sparse samples were inspected.

If `ffmpeg` is unavailable, use the current platform's supported video inspection capability. If no video inspection tool exists, request an uploaded contact sheet or selected frames and mark motion/audio analysis as unavailable.

## Stage 4: Analyze the video

Create a timestamped scene and shot log. Separate direct observations from interpretations.

For each scene or shot, record where observable:

- start/end timestamp (exact only when measured; otherwise approximate);
- shot type and subject scale;
- camera angle, height, lens/perspective impression, movement and stability;
- composition, subject placement, negative space and depth layers;
- subject/character appearance, silhouette, proportions, clothing and props;
- action, pose changes, gesture, locomotion and interaction;
- environment, set dressing, background movement and spatial layout;
- lighting direction, softness, contrast, color palette, atmosphere and materials;
- transitions, cuts, overlays, titles, captions and graphic treatment;
- pacing, shot duration pattern, pauses, escalation and rhythm;
- audio observations only if audio was actually accessible and listened to: speech, music, ambience, effects, timing and broad mix relationships.

Do not identify people or infer sensitive personal attributes. Do not infer private facts, exact camera/lens settings, production software, or creator intent from appearance alone.

## Stage 5: Convert observations into a transferable blueprint

Produce these sections:

1. **Source and evidence report**
   - source reference, access method, rights status supplied by user;
   - tools actually used and versions if known;
   - duration/format metadata if verified;
   - inspection coverage, sampling interval and limitations.

2. **Creative DNA**
   - broad genre, tone, visual language, palette, contrast, texture/material language;
   - composition and camera grammar;
   - motion/acting language;
   - editing rhythm and sound character.

3. **Scene map**
   - ordered scenes with approximate duration, purpose and visual changes.

4. **Shot breakdown**
   - timestamped rows with framing, camera, action, environment, lighting, transition and confidence.

5. **Character and asset observations**
   - only visible, production-relevant traits;
   - separate stable design traits from temporary pose, wardrobe or prop state.

6. **Motion and camera principles**
   - movement arcs, anticipation, follow-through, holds, camera tracking, pans, pushes, reveals and transitions as observed.

7. **Reusable style specification**
   - actionable design tokens and constraints that can be implemented in the project's Three.js/GSAP/Remotion pipeline.

8. **Original adaptation plan**
   - what to borrow at the level of general techniques;
   - what to change to create a distinct work;
   - suggested original shots for the user's subject and story.

9. **Uncertainty and missing evidence**
   - inaccessible portions, sparse samples, unverified metadata, absent audio, and ambiguous observations.

## Rights, originality and safety

- Treat a reference as analysis input, not permission to reuse it.
- Do not reproduce copyrighted footage, music, dialogue, scripts, logos, distinctive characters, or exact shot sequences unless the user has supplied rights/permission or the material is otherwise lawfully reusable.
- Do not create a frame-for-frame clone of an unlicensed work. Extract high-level techniques such as camera movement, contrast, pacing, silhouette readability, or broad composition, then design original scenes, characters, assets and wording.
- Do not imitate a living artist's style. Describe observable visual attributes and create an original direction.
- Do not copy a real person's face or voice. Use only properly authorized likeness/voice assets.
- Avoid detailed reconstruction of dangerous real-world acts. For violent or risky references, keep analysis high-level and non-operational; do not reproduce actionable attack sequences, weapon details, or evasion methods.
- Respect platform terms, privacy, copyright, and access restrictions.

## Project handoff

Save outputs under the active project:

- `production/references/video-reference-report.md`
- `production/references/shot-breakdown.csv` (only if a CSV is useful and supported by the project)
- `production/references/style-blueprint.md`
- `production/references/source-manifest.json`

Do not overwrite existing reference reports. Add a dated or uniquely named report when one already exists.

Pass the approved style blueprint to `visual-style-direction`, scene/shot findings to `storyboard-previsualization` and `shot-direction`, and relevant motion observations to `performance-direction` and `animation-library`. The downstream skills must still create an original storyboard and shot plan; the reference report is not an instruction to copy the source.

For this repository's core pipeline, implement the resulting plan with verified Three.js, GSAP and Remotion tools. Do not introduce Blender.

## Completion checklist

- [ ] Source access was verified, not assumed.
- [ ] Rights/access limitations were respected.
- [ ] Tool availability and versions were checked before invocation.
- [ ] Technical metadata is evidence-backed or marked unknown.
- [ ] Sampling coverage and timestamps are documented.
- [ ] Observations are separated from interpretations.
- [ ] Audio claims are made only if audio was inspected.
- [ ] A structured scene map and shot breakdown exist.
- [ ] The adaptation plan is original and avoids protected expression.
- [ ] Uncertainty and limitations are explicit.
- [ ] Outputs are saved without overwriting existing user work.
- [ ] Downstream handoff is ready for storyboard and shot approval.
