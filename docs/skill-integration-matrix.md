# Skill Integration Matrix

This document defines how the imported specialist packages fit the repository's no-Blender production pipeline. It is a routing and precedence contract, not a replacement for the original skill instructions.

## Core routing

| Stage | Primary local skills | Supporting skills | Main handoff |
|---|---|---|---|
| Creative | `story-development`, `character-design` | `visual-style-direction`, `production-design-direction`, `storyboard-previsualization`, `performance-direction`, `viral-animated-shorts-3d`, `blocky-story-animation` | Approved brief, story, script, character bible, visual direction, storyboard |
| Asset | `sculta`, `3d-asset-production`, `asset-integration` | `threejs-fundamentals`, `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-loaders`, `threejs-asset-pipeline`, `threejs-performance`, `asset-and-environment`, `3d-scene-building` | Validated assets, manifest, environment and prop packages |
| Cinematography | `shot-director`, `shot-direction` | `cinematic-shot-direction`, `lighting-direction`, `threejs-lighting` | Approved shot list, camera plan, lighting plan |
| Scene assembly | `threejs-scene-composition` | `threejs-postprocessing`, `threejs-shaders`, `threejs-performance`, `threejs-loaders` | Reproducible Three.js scene and frame-capture contract |
| Render bridge | `threejs-remotion-bridge` | `remotion-best-practices`, `remotion-create`, `remotion-render` | Frame-synchronized ThreeCanvas composition, diagnostic frames and repeatability evidence |
| Animation | `animation-library`, `animation`, `threejs-animation` | `performance-direction`, `gsap-core`, `gsap-timeline`, `gsap-utils`, `gsap-performance`; optional GSAP plugins/framework skills as required | Frame-sampled character poses, rig mappings, deterministic shot timelines |
| Post-production | `audio-and-compositing`, `editing-montage` | `music-supervision-scoring`, `sound-design-foley`, relevant Remotion skills | Edit plan, audio, captions, preview and final render |
| QA & delivery | `quality-control`, `generated-media-qa` | `threejs-scene-composition`, relevant Remotion render/license skills | Evidence-backed QA report and verified deliverables |

## Important skill boundaries

### Creative and performance

- `visual-style-direction` defines the portable visual grammar: invariants, variables, palette, material, typography, camera and motion language, continuity and proof frames.
- `production-design-direction` defines the physical/graphic world: spaces, props, materials, world rules and continuity.
- `storyboard-previsualization` proves sequence logic and timing before expensive asset or scene work.
- `performance-direction` defines playable character behavior and voice/gesture beats. It does not supply a rig or implement animation.

### Asset preparation and scene composition

- `3d-asset-production` prepares individual assets for a receiving runtime. It may discuss DCC or interchange formats, but this project must not use Blender or Blender Python. Select only workflows supported by the available tools and target Three.js loader.
- `threejs-scene-composition` builds and validates complete Three.js scenes. It consumes approved assets and does not replace mesh modeling, topology repair or rig authoring.
- `threejs-remotion-bridge` owns the Three.js-to-Remotion frame-capture handoff. Use @remotion/three ThreeCanvas and frame-derived declarative state; static validation is not proof of a working render.
- Sculta is an external runtime with bundled instructions. Verify its actual capabilities and exported file format before handoff.
- `asset-integration` owns the Sculta-to-Three.js handoff contract: self-contained GLB, per-project manifest, structural validation, and real GLTFLoader/visual acceptance. Its validator is not a substitute for a runtime import test.
- Sculta documents Z-up modeling coordinates while glTF uses Y-up. Verify the actual exporter conversion and record axes/units; never apply an unverified blanket rotation.

### Shot direction and lighting

- `shot-director` is the project's primary shot-planning authority.
- `cinematic-shot-direction` adds general cinematography coverage and editorial-function guidance. If it conflicts with the approved Shot Director output or project shot schema, preserve the project shot plan and use only compatible insights.
- `lighting-direction` provides a lighting brief. `threejs-lighting` and the actual scene code implement it. A written lighting brief is not evidence that the render matches it.

### Animation and timeline

- `performance-direction` specifies intention and visible behavior.
- GSAP/Three.js skills implement motion only after the character control interface is verified.
- Each animated property must have one clear owner. Timelines should be deterministic and seekable for frame-based rendering; do not rely on cumulative wall-clock updates for final capture.

### Editing, sound and delivery

- `editing-montage` determines shot order, duration, rhythm and transitions. Remotion implements the composition and render.
- `music-supervision-scoring` determines the music brief, cue placement, licensing path and mix handoff. It does not grant rights to any track.
- `sound-design-foley` plans and reviews effects, Foley and ambience. It does not create an audio file unless an available, verified tool is used.
- Remotion skills describe project/runtime practices; they do not mean Remotion is installed or that every optional Remotion feature is needed.

### QA

- `generated-media-qa` broadens the review to provenance, accessibility, rights, content integrity and delivery acceptance.
- `quality-control` applies project-specific technical and render checks.
- Report measured facts separately from subjective judgments. Do not mark a stage passed merely because its planning document exists.

## Precedence when guidance conflicts

1. User constraints, permissions, safety and root `instructions.md`.
2. Approved `production/brief.md`, project configuration and explicit production decisions.
3. Project department workflow and adapters.
4. Original specialist skill guidance within its defined scope.
5. Generic examples, defaults and heuristics.

Additional rules:
- Never use Blender or Blender Python.
- Never install dependencies or invoke paid services without required permission.
- Never invent a tool invocation, API, export format, rig interface or runtime capability.
- Verify actual installed runtime versions. The imported Three.js skill set includes different target revisions; those are source context, not a shared project version.
- When two skills overlap, assign one primary owner and treat the other as supporting guidance. Keep one authoritative artifact for each decision (for example, one approved shot list and one edit decision list).
- Preserve original imported files. Put project-specific routing and adaptations in this matrix, root instructions or adapter skills instead of rewriting source packages.

## Handoff contract

Every department handoff should record:
- stable artifact paths and IDs;
- inputs and upstream approvals;
- decisions and assumptions;
- output format and actual tool/version used;
- validation performed and result;
- known limitations and unresolved blockers.

A downstream stage must verify the handoff it consumes. A filename or a skill recommendation alone does not prove that an asset, shot, animation, sound cue or render exists and works.
