# Department-based animation production system

The orchestrator assigns work in production order. Specialist skills are reusable modules, not six separate agents that all need to read every file. Load only the skills relevant to the current task, and pass explicit artifacts between departments.

## 01. Creative department

**Purpose:** turn the idea into a production-ready creative brief and a coherent visual language.

Use:
- `.agents/skills/story-development/` for premise, story, script, beats and scene breakdown.
- `.agents/skills/character-design/` for character identity and design handoff.
- `.agents/skills/visual-style-direction/` for a portable visual grammar, style rules and continuity.
- `.agents/skills/production-design-direction/` for sets, locations, props, world rules and design continuity.
- `.agents/skills/storyboard-previsualization/` for beat boards, shot boards, animatics and previs.
- `.agents/skills/performance-direction/` when acting, gesture, gaze, expression or voice performance needs direction.
- `.agents/skills/viral-animated-shorts-3d/` and `.agents/skills/blocky-story-animation/` when the brief benefits from their short-form or stickman/blocky production techniques.

Required outputs:
- `production/brief.md`
- `production/story.md`
- `production/script.md`
- `production/character-bible.md`
- `production/visual-direction.md`
- `production/storyboard/`

## 02. Asset department

**Purpose:** create, prepare, validate and organize reusable assets and the 3D world ingredients.

Use:
- `.agents/skills/sculta/` for supported procedural/modeling asset creation, after verifying the actual Sculta runtime and export contract.
- `.agents/skills/3d-asset-production/` to prepare generated, scanned or modeled assets for downstream use: scale, axes, topology, UVs, materials, optimization, rig handoff and validation.
- Relevant original Three.js specialists: `threejs-fundamentals`, `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-loaders`, `threejs-asset-pipeline`, and `threejs-performance`.
- `.agents/skills/threejs-scene-composition/` when the task is complete scene assembly, lighting, camera/scene setup, deterministic capture or scene QA. It consumes prepared assets; it is not a mesh-modeling substitute.
- `.agents/skills/asset-and-environment/` and `.agents/skills/3d-scene-building/` as project adapters.

Required outputs:
- `production/asset-manifest.json`
- `assets/characters/`
- `assets/props/`
- `assets/environments/`
- `scenes/`

Do not assume Sculta provides a rig, a particular export format or direct Three.js compatibility. Verify the exported file and test the actual loader before treating the handoff as complete.

## 03. Cinematography department

**Purpose:** direct every shot and ensure camera, lighting and visual continuity.

Use:
- `.agents/skills/shot-director/` as the primary project shot-planning authority, including its bundled references.
- `.agents/skills/cinematic-shot-direction/` as complementary coverage, framing, lens/perspective, blocking and editorial-function guidance. It does not replace the project's Shot Director method or adapter.
- `.agents/skills/lighting-direction/` for motivated light sources, direction, quality, contrast, exposure, color and continuity.
- `.agents/skills/shot-direction/` to translate the approved shot plan into the project's Three.js camera behavior.
- `threejs-lighting` and `threejs-scene-composition` to implement and test the plan in the actual scene.

Required outputs:
- `production/shot-list.md`
- `production/camera-plan.md`
- `production/lighting-plan.md`
- `production/continuity-report.md`

The written direction is not proof of a working camera or lighting setup. Render representative frames and inspect them.

## 04. Animation department

**Purpose:** implement directed performance and animate characters, props and cameras with reproducible timing.

Use:
- `.agents/skills/performance-direction/` for objectives, playable beats, gesture, gaze, expression and voice alignment.
- `.agents/skills/animation/` as the project animation adapter.
- Original `threejs-animation` plus `gsap-core`, `gsap-timeline`, `gsap-utils`, and `gsap-performance` for appropriate timeline work.
- `gsap-plugins`, `gsap-frameworks`, `gsap-react` or `gsap-scrolltrigger` only when the actual project integration needs them and the required package/plugin is available.

Required outputs:
- `src/animation/`
- `production/animation-cues.json`
- deterministic timeline tests at representative frame/time values.

Important: performance direction says what the character should communicate; it does not create a rig. Verify the asset's real rig/morph/control interface before implementing animation. For a 2D stickman in a 3D world, use a supported 2D rig or procedural Three.js representation rather than pretending Sculta provides skeletal controls.

## 05. Post-production department

**Purpose:** assemble the edit, sound, captions and final video.

Use:
- `.agents/skills/editing-montage/` for shot selection, story rhythm, pacing, continuity, transitions and edit revisions.
- `.agents/skills/music-supervision-scoring/` for score briefs, cue planning, rights and music QA.
- `.agents/skills/sound-design-foley/` for Foley, effects, ambience, transitions and sound QA.
- Relevant Remotion skills: `remotion-best-practices`, `remotion-create`, `remotion-docs`, `remotion-elements`, `remotion-multimedia`, `remotion-captions`, `remotion-render` and `remotion-markup`.
- Read `remotion-license` before distribution or commercial use. Use `remotion-upgrade` only when upgrading. Maps, interactivity and SaaS skills are optional and not default dependencies.
- `.agents/skills/audio-and-compositing/` as the project adapter.

Required outputs:
- `production/edit-decision-list.md`
- `production/audio/`
- `production/captions/`
- `renders/preview.mp4`
- `renders/final.mp4`

HyperFrames and other optional composition systems remain separate, explicitly selected workflows. Never invoke paid, credit-consuming or telemetry-producing features without checking the actual skill instructions and obtaining required approval.

## 06. Quality assurance and delivery

**Purpose:** make an evidence-backed release decision across every department.

Use:
- `.agents/skills/generated-media-qa/` for broad generated-media acceptance, provenance, accessibility, rights and delivery-readiness review.
- `.agents/skills/quality-control/` for project-specific technical, visual, continuity, audio and render checks.
- Relevant Three.js and Remotion QA guidance for deterministic scene capture and final composition.

Check:
- Story, visual style and character identity against approved references.
- Asset import integrity, scale, missing textures, unsupported formats and provenance.
- Camera continuity, composition, lighting and screen direction.
- Animation timing, collisions, jitter, deterministic seeking and character performance.
- Audio sync, loudness where specified, caption timing and readability.
- Render completion, video metadata, frame integrity and final playback.
- License and usage restrictions for models, textures, fonts, music, SFX, voices and references.

Required outputs:
- `production/qa/visual-review.md`
- `production/qa/technical-report.md`
- `production/completion-report.md`

Mark each check as passed, failed, not-run or not-applicable. Separate documented requirements, directly observed defects and subjective production heuristics. Automated checks do not prove subjective quality.

## Skill authenticity and conflict rules

1. Preserve original source packages, supporting references, scripts, templates, examples, assets and license notices.
2. Project-specific skills may coordinate or adapt specialist skills. Label them as adapters, not original imported packages.
3. A skill is marked bundled only after its source files are committed and verified.
4. Skills are instructions and reference material. They do not install or bundle Sculta, Three.js, GSAP, Remotion or other runtimes.
5. The root `instructions.md`, user constraints and approved project configuration take precedence over generic specialist examples.
6. The primary Shot Director skill remains authoritative for this project's shot plan; cinematic-shot-direction is complementary, not a competing replacement.
7. Three.js source skills target different revisions. The project must choose and pin one runtime version, then validate addon and loader compatibility. Do not treat a skill's example version as the project's installed version.
8. Do not copy provider-specific invocation syntax into the project unless that provider is actually selected and its current documentation has been checked.
9. Do not use Blender or Blender Python anywhere in this production system.
10. Load specialists on demand. Do not make every agent read every skill for every task.

## Department execution order

`Creative → Asset → Cinematography → Animation → Post-production → QA & Delivery`

Departments may collaborate or revisit earlier stages when QA identifies a defect. The orchestrator must preserve approved assets, shot plans and production state rather than silently replacing them.
