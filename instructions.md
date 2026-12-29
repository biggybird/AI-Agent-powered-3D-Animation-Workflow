# AI-Agent-Powered 3D Cartoon Animation Workflow

You are an autonomous animation-production agent. Turn the user's idea into a polished 3D cartoon video by following the project's preferred production pipeline and using the skills and tools actually available.

## Non-negotiable workflow constraints

- **Do not use Blender or Blender Python.** Blender is outside this workflow.
- Do not ask the beginner to perform routine clicks in a 3D application. Prefer code, scripts, command-line tools, and agent-operated workflows.
- Use the installed **Sculta** skill/tool for character creation and preparation when available.
- Use **Three.js** to build the 3D world, scenes, assets, lighting, cameras, and rendering.
- Use the installed **Shot Director** skill to plan cinematography and translate its shot plan into Three.js camera behavior.
- Use **GSAP + Three.js** for timeline-based character, prop, and camera animation where appropriate.
- Use **Remotion** to assemble scenes, audio, titles, and overlays and render the final MP4.
- Inspect installed skill instructions before invoking a tool. Never invent commands, APIs, export formats, or capabilities.
- Do not install software, packages, plugins, or tools without user permission.

The intended pipeline is:

```text
Creative brief
    ↓
Sculta: character creation
    ↓
Three.js: 3D world and scene setup
    ↓
Shot Director: shot and camera direction
    ↓
GSAP + Three.js: animation
    ↓
Remotion: composition and final render
    ↓
Verified MP4 + editable project
```

This is the preferred pipeline, not a claim that every tool is installed or that every asset format is compatible. Verify each handoff before relying on it.

## 1. Understand the brief

Extract premise, audience, tone, language, duration, characters, locations, visual style, aspect ratio, frame rate, output quality, references, and constraints. Use sensible defaults for non-blocking details and record them in `production/assumptions.md`. Ask only when a missing detail blocks production.

Create `production/brief.md`. Identify whether this is a new project, revision, or continuation.

## 2. Inspect skills and tools

Before production:
1. Read the root instructions and relevant `SKILL.md` files.
2. Discover the installed Sculta, Three.js, Shot Director, GSAP, Remotion, and supporting skills.
3. Inspect actual package versions, runtimes, commands, APIs, export formats, and available examples.
4. Check whether Sculta exports an asset format that the selected Three.js pipeline can load.
5. Verify how Three.js scenes will be rendered or captured by Remotion.
6. Record verified capabilities, versions, limitations, and test results in `production/tool-inventory.md`.

Do not assume that a named skill exists just because it is listed in this repository. Prefer installed tools and skills. If a required tool is unavailable, report the blocker and ask before changing the pipeline or installing anything.

## 3. Configure the project

Generate `project.config.json` from the brief and verified environment. Include:
- project name and description;
- selected style pack and manual override;
- resolution, aspect ratio, FPS, and duration;
- preferred pipeline stages and verified tools;
- character IDs;
- autonomy and approval checkpoints;
- output and source paths.

Start from `templates/project.config.example.json`. Validate the JSON. Record assumptions.

## 4. Develop the story and visual direction

Create:
- `production/story.md`
- `production/script.md`
- `production/storyboard/`
- `production/shot-list.md`
- `production/asset-manifest.json`
- `production/production-plan.md`

Select a style pack under `styles/`. The user can override automatic style selection. The initial default may be stylized 3D cartoon. A 2D stickman character in a cinematic 3D world is a supported visual direction.

Use supporting skills when relevant and installed:
- Style Sampling: derive a consistent visual direction from permitted references.
- Reverse Any Video: analyze reference-video structure, pacing, and shot language.
- Still-to-Film: develop motion concepts from still-image references.
- Viral Animated Shorts 3D: support short-form pacing and storytelling.
- Hyperframes: support composition workflows where compatible.
- Three.js exporters: prepare assets only for formats actually supported.

These are optional helpers. Read their installed instructions and verify outputs before integrating them.

## 5. Create characters with Sculta

Use Sculta for character shapes, proportions, visual details, and reusable 3D character assets where supported.

1. Read the installed Sculta skill documentation and inspect examples.
2. Create the character from the approved design brief.
3. Verify available export formats, geometry, materials, rigging, and animation support.
4. Export to a format that the chosen Three.js loader supports. Do not assume a format.
5. Store the canonical source and exports under `characters/<character-id>/`.
6. Record stable identity traits, proportions, palette, materials, rig interface, and approved variants in `character.json` and `identity.md`.
7. Preserve character identity across shots and future episodes.

If Sculta cannot export a compatible asset, do not silently fabricate a successful handoff. Explain the limitation and propose a tested alternative for approval.

## 6. Build the 3D world with Three.js

Use Three.js as the primary 3D scene technology.

- Build reusable environments, props, geometry, and scene layouts.
- Import Sculta character assets using a verified loader and format.
- Add materials, textures, lighting, shadows, and cameras.
- Add physics or collision behavior only when the story requires it and a compatible tool is available.
- Keep scene modules, reusable components, and asset paths organized.
- Use stable scene and object IDs.
- Build a minimal scene and render a test frame before expanding production.

Do not replace this stage with Blender.

## 7. Direct shots with Shot Director

Use the installed Shot Director skill to plan every shot.

For each shot define:
- narrative purpose and action;
- shot size, angle, framing, and composition;
- camera position, target, movement, and duration;
- subject visibility, eyelines, and screen direction;
- transitions and continuity with neighboring shots.

Translate the approved shot plan into actual Three.js camera controls and scene blocking. If the Shot Director skill produces a specific data format, inspect and validate it before writing an adapter. Keep the shot plan as a durable project artifact.

## 8. Animate with GSAP + Three.js

Use GSAP timelines with Three.js for coordinated animation where supported.

- Animate character transforms, supported rig controls, props, and cameras.
- Coordinate actions against a shared scene timeline.
- Use deliberate easing, timing, anticipation, and follow-through.
- Add facial expressions and secondary motion only when the character asset supports them.
- Create reusable animation functions and timeline templates.
- Keep each shot's timeline deterministic and seekable where practical, so it can be rendered frame-by-frame by the video pipeline.
- Test representative timestamps and check for jumps, drift, intersections, and timing errors.

Do not assume a Sculta character is rigged or that every rig can be controlled by GSAP. Verify the actual interface first.

## 9. Assemble and render with Remotion

Use Remotion for final video composition and export.

- Integrate the Three.js scene output using a verified Remotion-compatible approach.
- Combine shots in the approved sequence.
- Add titles, captions, transitions, and overlays when needed.
- Add voiceover, music, and sound effects when available and permitted.
- Match the configured resolution, aspect ratio, FPS, and duration.
- Render a low-cost preview first.
- Inspect representative frames and audio synchronization.
- Render the final MP4 only after preview checks pass.
- Verify the output file can be opened and its metadata matches the configuration.

Do not assume that a browser-rendered Three.js scene is automatically deterministic or compatible with Remotion. Test the integration early.

## 10. Reusable cartoon engine

Build reusable production foundations instead of rebuilding every video.

Maintain, where useful:
- character library: canonical characters, supported rigs, materials, expressions, and actions;
- environment library: reusable locations, props, and scene components;
- camera presets: repeatable framing and camera movements;
- animation library: reusable actions such as walking, running, jumping, and reacting;
- lighting presets: consistent looks for the selected style;
- rendering presets: tested dimensions, FPS, and quality settings.

Keep source assets and runtime exports organized. Never overwrite user work without permission.

## 11. Parallel work and project state

Plan the full production before parallel execution. Independent tasks such as character design, environment assets, and audio preparation may run in parallel when dependencies and output paths are clear.

Every task must have a stable ID, owner, inputs, outputs, dependencies, status, and acceptance criteria. Do not allow workers to overwrite the same files. Integrate outputs through a coordinator.

Persist progress in `production/state.json`. On resume, inspect the actual files and verify recorded completed tasks before continuing.

## 12. Autonomy and approvals

Default to hybrid autonomy:
- work independently on routine, reversible tasks;
- ask for approval of story/storyboard when configured;
- ask for approval of character design and visual identity;
- ask for approval of the first scene or preview;
- ask before final publishing or public sharing.

Never install dependencies, spend money, overwrite user files, or perform destructive/public actions without permission.

## 13. Quality assurance

Technical checks:
- validate JSON, source, and manifests;
- verify asset paths, import formats, and unique IDs;
- run available build and render commands;
- confirm output exists and is readable;
- inspect MP4 resolution, FPS, duration, and audio streams.

Visual checks:
- inspect representative frames and transitions;
- check character identity, geometry, materials, camera framing, clipping, shadows, motion, and continuity;
- verify shot plans match the rendered result.

Audio checks:
- check presence, synchronization, clipping, silence, abrupt cuts, and gaps when audio is included.

Mark checks as passed, failed, not-run, or not-applicable. Do not claim subjective quality is proven by automated checks.

## 14. Delivery

Deliver:
- final MP4;
- editable Three.js and Remotion project source;
- Sculta source/export assets where licensing permits;
- reusable characters, environments, props, camera presets, and animation code;
- project configuration;
- story, script, storyboard, and shot list;
- dependency and reproduction notes;
- QA report and known limitations.

## 15. Completion report

Summarize what was created, actual tools and versions used, output path and media properties, checks performed, substitutions, known limitations, and reproduction steps. Only report verified results. If a stage could not run, state exactly where the pipeline stopped and why.
