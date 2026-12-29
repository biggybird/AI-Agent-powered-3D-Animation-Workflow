# Department-based animation production system

This department structure is the production plan for the repository. The orchestrator assigns work to departments in order, while specialist skills remain independent, reusable modules.

## 01. Creative department

**Purpose:** turn the idea into a production-ready creative brief.

Core responsibilities:
- Story development, brainstorming, premise, script and beat structure.
- Character design and character identity sheets.
- Viral-short pacing and audience retention.
- Creative approval before asset production.

Source skill packages to use:
- Existing local project skills: `.agents/skills/story-development/`, `.agents/skills/character-design/`, `.agents/skills/viral-animated-shorts-3d/`.
- Original source skills when present: brainstorming and any dedicated story/character skills from the supplied archive.

Required outputs:
- `production/brief.md`
- `production/story.md`
- `production/script.md`
- `production/character-bible.md`
- `production/storyboard/`

## 02. Asset department

**Purpose:** create, validate and organize every reusable visual asset and the 3D world.

Core responsibilities:
- Sculta for supported modeled geometry and static assets.
- Three.js fundamentals, geometry, materials, loaders and asset pipeline.
- Environment, props, character asset assembly, lighting-ready scene assets.
- Validate file formats and import compatibility before production depends on them.

Original Three.js specialist skills to bundle and read locally:
- `threejs-fundamentals`
- `threejs-geometry`
- `threejs-materials`
- `threejs-loaders`
- `threejs-asset-pipeline`
- `threejs-textures`
- `threejs-lighting`
- `threejs-performance`
- `threejs-exporters` (optional export support; use only when relevant)

Also keep the actual Sculta skill package and the project's asset/environment and scene-building skills.

Required outputs:
- `production/asset-manifest.json`
- `assets/characters/`
- `assets/props/`
- `assets/environments/`
- `scenes/`

## 03. Cinematography department

**Purpose:** direct every shot and ensure visual continuity.

Core responsibilities:
- Shot Director for framing, composition, camera movement, screen direction, depth and shot transitions.
- Shot planning, camera blocking, lens/framing choices and continuity review.
- Translate approved camera plans into executable Three.js camera instructions.

Use the original Shot Director skill and its complete `references/` directory. Keep the project's `shot-direction` adapter as the bridge to Three.js; it is not a replacement for the original skill.

Required outputs:
- `production/shot-list.md`
- `production/camera-plan.md`
- `production/continuity-report.md`

## 04. Animation department

**Purpose:** animate characters, props and cameras with deterministic timelines.

Original GSAP skills to bundle and read locally:
- `gsap-core`
- `gsap-timeline`
- `gsap-utils`
- `gsap-performance`
- `gsap-plugins` (only when the required plugin is available and licensed)
- `gsap-frameworks`
- `gsap-react` (only for React-based integration)
- `gsap-scrolltrigger` (optional; generally not needed for linear video shots)

Also use original `threejs-animation` and the project's animation/character-action skills.

Important: Sculta is a modeling/geometry stage, not an assumed skeletal animation system. Verify rigging capabilities. If a character is a 2D stickman in a 3D world, use a supported 2D rig or procedural Three.js representation rather than pretending Sculta provides a character rig.

Required outputs:
- `src/animation/`
- `production/animation-cues.json`
- deterministic timeline tests at representative frame/time values.

## 05. Post-production department

**Purpose:** assemble the final video, sound, captions and delivery renders.

Original Remotion skills to bundle and read locally:
- `remotion-best-practices`
- `remotion-create`
- `remotion-docs`
- `remotion-elements`
- `remotion-multimedia`
- `remotion-captions`
- `remotion-render`
- `remotion-markup`
- `remotion-upgrade` (use when upgrading)
- `remotion-license` (read before distribution or commercial use)

Keep specialized Remotion skills such as maps, interactivity and SaaS isolated as optional capabilities, not default dependencies.

HyperFrames is optional and must remain a separate, explicitly selected workflow. Never invoke paid, credit-consuming or telemetry-producing features without checking the actual local skill instructions and obtaining user approval where required.

Required outputs:
- `production/audio/`
- `production/captions/`
- `renders/preview.mp4`
- `renders/final.mp4`

## 06. Quality assurance and delivery

This is a cross-department gate, not an afterthought.

Check:
- Story and character consistency.
- Asset import integrity, missing textures and unsupported formats.
- Camera continuity, composition and screen direction.
- Animation timing, collisions, jitter and determinism.
- Audio sync, caption timing and readability.
- Render completion, video metadata, frame integrity and final playback.

Required outputs:
- `production/qa/visual-review.md`
- `production/qa/technical-report.md`
- `production/completion-report.md`

## Skill authenticity and import rules

1. Prefer the original skill package from the user's supplied archives. Preserve its real `SKILL.md`, frontmatter, reference files, scripts, templates, examples and assets.
2. Never create a fake specialist skill that merely instructs the agent to search the internet for a skill or documentation.
3. Project-specific skills may coordinate departments or adapt a real skill to this repository. Label them as **project orchestrators/adapters**, not as imported original skills.
4. A skill is marked **bundled** only after its source files have been committed and verified in this repository.
5. Do not flatten or discard supporting directories. Preserve relative paths and attribution/license files.
6. The skill files are instructions and reference material. They do not install or bundle the Three.js, GSAP, Remotion or Sculta runtimes.
7. Do not use Blender or Blender Python anywhere in this production system.
8. Load specialist skills on demand by department. The orchestrator must not read every unrelated skill for every task.

## Department execution order

`Creative → Asset → Cinematography → Animation → Post-production → QA & Delivery`

Departments may collaborate or revisit earlier stages when QA identifies a defect, but the orchestrator must preserve approved assets, shot plans and production state rather than silently replacing them.
