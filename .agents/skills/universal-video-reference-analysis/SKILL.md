---
name: universal-video-reference-analysis
description: Reverse-engineer accessible reference videos into timestamped, evidence-backed, shot-by-shot production blueprints. Use for uploaded clips or public video URLs before storyboarding, style direction, animation planning, or rebuilding a video with the repository's Three.js, GSAP, and Remotion pipeline.
---

# Universal Video Reference Analysis

## Mission

Turn an accessible reference video into a **verifiable production blueprint** for an original animation. Explain what is visible, how the sequence is structured, what production method is plausible, and how to build an original version with this repository's tools.

This skill is an analysis and handoff workflow, not a universal video downloader, video-generation engine, or promise of access to every website. A URL is only an input candidate: verify that the actual video content can be inspected.

## Non-negotiable project constraints

- Do not use Blender or Blender Python. The target production stack is Sculta (when available), Three.js, GSAP, and Remotion.
- Do not install packages, CLIs, models, browser extensions, or plugins without the user's permission.
- Do not invent commands, APIs, tool capabilities, metadata, timestamps, or analysis results.
- Treat a thumbnail, page title, search snippet, or transcript as partial evidence, not proof that the video was watched.
- Never bypass logins, age gates, paywalls, DRM, private access controls, rate limits, or platform restrictions. Do not scrape authenticated sessions or use undocumented endpoints.
- Respect copyright, privacy, platform terms, and the user's rights to the source. Analysis is not permission to reuse footage, music, dialogue, logos, likenesses, or distinctive characters.
- Keep dangerous real-world actions at a high level. Do not create operational reconstructions of violence or wrongdoing.

## Input and intent

Accept one or more of:

1. A video file uploaded by the user or already present in the active project.
2. A direct, publicly accessible video URL that an available tool can lawfully inspect.
3. A public webpage containing a video, but only if the current environment can inspect the actual video content.
4. A contact sheet, screenshots, or extracted frames supplied by the user. Mark motion, timing, and audio as unavailable unless separately evidenced.

Infer or collect the user's purpose: understand style, study cinematography, identify production methods, extract a shot list, analyze pacing/audio/overlays, or prepare an original remake plan. Also note intended subject, target duration, aspect ratio, FPS, and output format when known. Ask only one concise question if a missing choice blocks useful work; otherwise proceed with explicit assumptions.

## Stage 0: Capability and access preflight

1. Identify the exact source and whether it is a local file, direct media URL, public webpage, or supplied images.
2. For a local file, verify the path exists and is readable. For a URL, verify the actual media stream or inspectable video is accessible.
3. Check only tools that are actually available in this agent environment. Record observed versions and capabilities.
4. Check for `ffmpeg` / `ffprobe` before invoking them. Do not assume they are installed.
5. If the optional `watch-skill` CLI is already installed, its documented workflow may be used for scene-aware frame sampling, OCR, captions/transcription, persistent indexing, timestamped follow-up questions, and cross-video search. Start with `watch-skill doctor --json`; follow the installed CLI's own help and skill documentation. Do not install it automatically.
6. If the optional `rea-video` CLI is already installed, its documented workflow may be used for shot decomposition, measured visual/audio evidence, production-method clues, subtitle/overlay analysis, and structured remake planning. Start with `rea-video --help` and inspect the installed version's help/docs before using any subcommand. Do not install it automatically.
7. These are optional external engines, not bundled components of this repository. Their presence must be verified independently. Never claim either engine ran unless it actually ran.
8. If neither CLI is available, continue with the platform's real video-inspection tools, local media utilities that are already installed, or user-supplied frames. If no usable visual inspection path exists, explain the blocker and request a video upload or timestamped frames.

### Source-access outcomes

Use one explicit status:
- `VIDEO_INSPECTED`: actual video frames or video content were inspected.
- `FRAMES_ONLY`: only supplied/extracted still frames were inspected.
- `TRANSCRIPT_ONLY`: only captions or transcript were available.
- `METADATA_ONLY`: only page or media metadata was available.
- `INACCESSIBLE`: actual content could not be inspected.

Do not promote a partial status to `VIDEO_INSPECTED`.

## Stage 1: Technical inventory

For local media, use installed `ffprobe` when available to record:
- duration, container, video/audio streams and codecs;
- dimensions, display aspect ratio, pixel aspect ratio and rotation;
- nominal and average frame rate, frame count if available, and variable-frame-rate indications;
- audio sample rate, channels and duration.

For remote media, record only metadata exposed by the accessible page or stream. Mark unavailable values as `unknown`. Never infer exact resolution, FPS, duration, codec, or camera settings from appearance.

Record:
- source identifier and access route (do not expose private tokens or signed URLs in reports);
- access status;
- tools and versions actually used;
- rights status as stated by the user, or `not stated`;
- technical metadata and unknown fields.

## Stage 2: Scene and shot segmentation

Use a two-pass approach. Do not blindly extract every frame.

### Pass A: Whole-video overview
- Establish duration and a coarse chronological overview.
- Create a contact sheet or representative timestamped samples using available tools.
- Identify likely scene changes, hard cuts, transitions, and major action changes.
- Use transcript/caption topic changes and audio events only as supporting cues, not as proof of a visual cut.
- Keep source timestamps and original ordering.

### Pass B: Shot-level inspection
- Inspect frames around each likely cut and transition.
- Add denser samples where movement, a reveal, a camera move, or continuity is unclear.
- For short clips, cover the full sequence. For long videos, sample every scene and disclose the sampling interval and omissions.
- Use perceptual deduplication or scene-aware sampling only when a verified tool provides it.
- If no scene detector exists, use uniform sampling and label boundaries as estimated.
- Never claim frame-by-frame review unless every relevant frame was actually inspected.

For each shot, preserve:
- shot ID and start/end timestamp;
- duration;
- boundary certainty (measured or estimated);
- representative frame timestamp(s);
- evidence source (frame, clip, transcript, OCR, metadata, audio).

## Stage 3: Evidence-led shot analysis

Separate **Observed**, **Measured**, and **Inferred** information.

For every shot, analyze what is actually available:

### Visual and cinematography
- shot scale/framing, angle, camera height, subject size and placement;
- composition, negative space, foreground/midground/background and depth;
- camera movement (pan, tilt, push, pull, orbit, track, handheld, locked-off), direction and approximate time span;
- subject movement, pose changes, gesture, locomotion, interaction, anticipation and follow-through;
- scene layout, props, set dressing and background motion;
- lighting direction, softness, contrast, color palette, atmosphere and visible materials;
- transitions, cuts, speed changes, freezes, zooms and reframing.

Do not claim exact lens, focal length, camera model, lighting gear, 3D software, or creator intent unless evidence directly supports it.

### Production-method classification
Classify each shot independently, not the whole video with one label. Use one of:
- live-action footage;
- AI-generated or AI-edited footage;
- 3D render;
- 2D animation;
- stop-motion;
- digital avatar / lip-sync;
- code/template or motion-graphics render;
- screen recording / screenshot;
- still image with pan/zoom;
- held frame;
- mixed or uncertain.

For each label provide:
- label and confidence (high / medium / low);
- visible or measurable evidence supporting it;
- counter-evidence or ambiguity;
- whether the label is measured, tool-inferred, or human/agent visual judgment.

Visual appearance alone is not definitive proof that a shot is AI-generated or 3D. Strong metadata or measured signals outrank aesthetic guesses. If evidence conflicts, use `uncertain` and explain why. A tool's benchmark or accuracy claims are not transferable to this project.

### Editing and packaging layer
Analyze this across the whole timeline as well as per shot, because overlays may span cuts:
- subtitles and captions: exact visible text only when legible, start/end times, position, line breaks and entrance/exit behavior;
- titles, callouts, labels, stickers, emoji, GIFs and picture-in-picture: timing, position, scale and persistence;
- text styling: approximate color, weight, outline, background, alignment and animation;
- cut rhythm, shot duration pattern, beat alignment, pauses and escalation;
- speed ramps, freeze frames, transitions and recurring visual motifs.

Do not invent exact fonts, colors, or subtitle timing. Use approximate labels when the measurements are not available. Do not reproduce long copyrighted dialogue or lyrics; summarize speech and use only brief necessary excerpts.

### Audio
Only analyze audio if it was actually accessible and listened to or processed by a verified tool:
- speech segments and timestamps; speaker turns only when distinguishable;
- music sections, broad energy, tempo impression and transitions;
- ambience and sound effects, their approximate timing and relationship to visible events;
- broad mix relationships such as voice foreground vs music bed.

Do not identify a specific song, artist, voice, BPM, key, or sound library without evidence. Machine transcription is unverified until checked; mark it as machine-generated and potentially inaccurate. If audio was not inspected, state `audio not analyzed`.

## Stage 4: Confidence and uncertainty

Every important conclusion must be traceable to evidence. Use:
- **High**: directly visible or measured with reliable evidence.
- **Medium**: supported by multiple clues but not conclusive.
- **Low**: plausible interpretation from sparse or ambiguous evidence.

For each low-confidence or disputed shot:
1. state what is uncertain;
2. identify the evidence that would resolve it;
3. request a closer frame, denser sample, or audio inspection only if it would materially change the production plan.

Never fill gaps with confident-sounding guesses. If the tool or agent cannot tell, say `cannot determine from available evidence`.

## Stage 5: Build a layered reference package

Create a compact, navigable package so agents can load only the detail they need. Use this layout under the active project:

```text
production/references/<reference-id>/
  VIDEO.md                 # layered index and concise overview
  overview.md              # creative DNA, scene map, evidence summary
  shot-timeline.md         # one compact row per shot
  shots/
    shot-001.md            # detailed shot evidence and adaptation
    shot-002.md
    ...
  style-blueprint.md       # transferable visual and motion rules
  remake-plan.md           # original project-specific plan
  source-manifest.json     # source, metadata, tools, coverage, limitations
  assets/                  # only user-authorized reference crops/stills
```

Do not create empty files or claim artifacts were saved if the environment cannot write them. Do not overwrite an existing reference package; use a unique reference ID or dated folder.

### VIDEO.md index format

Keep `VIDEO.md` token-efficient and layered:
1. **Card**: source ID, title if verified, duration if verified, access status, analysis date, overall confidence.
2. **Overview**: what the video contains, broad production mix, key creative principles, important limitations.
3. **Scene map**: ordered scene ranges and purposes.
4. **Shot index**: one concise line per shot with timestamp, duration, type label, confidence and link/path to its detailed shot note.
5. **Topic index**: characters, locations, props, visual motifs, audio cues and overlay topics with shot IDs.
6. **Evidence index**: where detailed observations, measured metadata, transcript/OCR and uncertain calls live.

A reader should be able to answer a broad question from the card/overview, find a moment from the shot index, and load only the relevant `shots/shot-NNN.md` for detail. Keep detailed analysis out of the top-level index.

### Per-shot note format

Each `shots/shot-NNN.md` should contain:
- timestamp range and duration;
- evidence inspected and representative frame paths;
- observed visuals;
- measured technical facts;
- inferred production method with confidence and reasons;
- camera/composition/motion/lighting/edit/audio observations;
- overlays and visible text;
- continuity links to preceding/following shots;
- unresolved questions;
- original adaptation notes for this project's toolchain.

### Shot timeline format

Use a Markdown table with:
`Shot | Time | Duration | Production type | Framing/camera | Main action | Transition | Confidence`.
Keep each cell concise and link the shot ID to its detailed note when links are supported.

### Source manifest

Record source type and non-sensitive identifier, access status, rights status supplied by user, tool names/versions, metadata, sampling strategy, number of inspected frames/shots, audio/OCR/transcription coverage, missing evidence, and known limitations. Do not store cookies, access tokens, private URLs, or credentials.

## Stage 6: Translate the reference into this repository's production language

Do not copy the source. Extract reusable principles and design a distinct result.

### Reusable style blueprint
Describe:
- visual hierarchy, palette, contrast and material language;
- framing and camera grammar;
- character silhouette and staging principles;
- motion timing, spacing, holds, anticipation and follow-through;
- editing rhythm and transition vocabulary;
- title/caption/overlay rules;
- sound roles and broad synchronization patterns.

Convert these into actionable design tokens or constraints, not vague adjectives.

### Original remake plan
For every source shot, decide whether the new project needs:
- a new Three.js scene/camera/asset;
- a GSAP-driven character, prop, or camera animation;
- a Remotion composition, title, chart, UI, caption, or overlay;
- a user-provided or properly licensed real asset;
- an original generated asset or clip, if a verified and approved generator exists;
- no recreation because the shot is source-specific or unnecessary.

Use these routing rules:
- **3D / stylized animation:** create original geometry/assets with Sculta if available, then implement in Three.js.
- **Code/template / motion graphics:** rebuild with React/Remotion and CSS/SVG/Canvas/Three.js as appropriate.
- **2D character in a 3D world:** preserve the 2D character language and stage it in the Three.js environment.
- **Live-action or screen-recording material:** list the footage/screens the user must supply or record; do not pretend code can recreate authentic real footage.
- **AI-generated source shots:** extract high-level motion/composition principles. Do not claim to recover the original prompt or model from appearance alone.
- **Mixed-media edits:** separate source footage, code-rendered sections, 3D scenes, overlays and audio into independent production tasks.

Respect the user's target aspect ratio, duration and FPS. If the target format differs from the reference, recompose shots deliberately; do not assume simple scaling will preserve composition.

### Handoff to existing skills
- Pass the approved visual principles to `visual-style-direction`.
- Pass the scene map and shot timeline to `storyboard-previsualization` and `shot-direction`.
- Pass acting and movement observations to `performance-direction` and `animation-library`.
- Pass camera and lighting observations to `shot-director` and `lighting-direction`.
- Pass edit rhythm, overlays and audio notes to `editing-montage`, `sound-design-foley`, and `music-supervision-scoring`.
- Use `visual-qa` and `generated-media-qa` to review the new output, not to assert that the reference was analyzed.

Downstream skills must create an original storyboard, shot plan, assets and animation. The reference package is evidence and inspiration, not an instruction to duplicate protected expression.

## Stage 7: Optional persistent video library

If the verified `watch-skill` engine is installed and configured, it may index watched videos for timestamped follow-up questions and cross-video search. Reuse an existing index entry instead of processing the same source again when the tool confirms the source identity and revision.

If the source file changes, treat it as a new revision. Do not assume an old index matches a changed file. Keep index IDs and paths in the manifest only when actually returned by the engine.

If no persistent index exists, the reference package remains the source of truth for follow-up work.

## Stage 8: Final response to the user

Summarize:
- what source was actually inspected;
- access status and tools actually used;
- number of scenes/shots and sampling coverage;
- strongest evidence-backed findings;
- production-method calls that remain uncertain;
- where the reference package was saved;
- what original production work is ready for approval.

Do not say "watched the video" if only frames, a transcript, metadata, or a thumbnail were available. Do not claim that all websites are supported.

## Completion checklist

- [ ] Actual video access was verified and access status assigned.
- [ ] No access controls or platform restrictions were bypassed.
- [ ] Tool availability and versions were verified before use.
- [ ] Technical metadata is measured or marked unknown.
- [ ] Scene/shot segmentation, sampling density and coverage are documented.
- [ ] Observed, measured and inferred claims are separated.
- [ ] Production-method labels are per-shot and include confidence/evidence.
- [ ] Overlay, caption and audio analysis is limited to inspected evidence.
- [ ] VIDEO.md index and detailed shot notes are coherent and navigable.
- [ ] Original adaptation is mapped to Sculta/Three.js/GSAP/Remotion without Blender.
- [ ] Copyright, privacy, safety and rights boundaries are respected.
- [ ] Existing user work was not overwritten.
- [ ] Downstream handoff and unresolved questions are explicit.
