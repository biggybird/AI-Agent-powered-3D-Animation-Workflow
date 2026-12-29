# Skill Catalog

The root `instructions.md` defines the workflow. The repository's skills are agent instructions/adapters, not bundled external tools. The orchestrator coordinates this preferred chain:

`Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion`

| Repository skill | Responsibility |
|---|---|
| animation-orchestrator | Coordinates the full pipeline, discovers external dependencies, manages approvals, and delivers the project |
| story-development | Story, script, beats, and scene breakdown |
| character-design | Project-specific character design and Sculta handoff guidance |
| asset-integration | Validates Sculta GLB exports and the Three.js GLTFLoader handoff |
| threejs-remotion-bridge | Connects Three.js scenes to deterministic Remotion frame rendering |
| animation-library | Provides reusable deterministic stick-figure motion clips and rig mapping contract |
| sculta | Bundled Sculta modeling skill instructions; the Sculta runtime remains external |
| 3d-cartoon-video-workflow | Bundled no-Blender pipeline guide for Sculta, Three.js, Shot Director, GSAP and Remotion |
| blocky-story-animation | Adapts character sheets, beat-timed gestures, storyboard gates, sound design and QA from the supplied Roblox-style package |
| viral-animated-shorts-3d | Builds original 2D-character-in-3D short videos with reference measurement and visual QA |
| asset-and-environment | Plans reusable props and environments |
| 3d-scene-building | Builds the 3D world and imports character assets with Three.js |
| shot-direction | Project adapter that invokes the bundled `shot-director` skill and translates its approved output into Three.js camera behavior |
| shot-director | Bundled cinematography skill: shot structure, camera language, movement, timing, continuity, and shot review |
| style-sampling | Bundled HyperFrames style-template workflow; use only when the user requests it and its dependencies/plan are available |
| universal-video-reference-analysis | Analyzes accessible user-provided videos into timestamped scene, shot, camera, motion, and style blueprints; does not promise universal website access |
| animation | Project-level animation adapter for supported characters, props, and cameras with GSAP + Three.js |
| threejs-fundamentals | Original Three.js Fundamentals skill imported from the supplied skill pack (targets r188) |
| threejs-geometry | Original Three.js Geometry skill imported from the supplied skill pack (targets r188) |
| threejs-materials | Original Three.js Materials skill imported from CloudAI-X/threejs-skills (targets r188) |
| threejs-textures | Original Three.js Textures skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-lighting | Original Three.js Lighting skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-animation | Original Three.js Animation skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-loaders | Original Three.js Loaders skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-asset-pipeline | Original Three.js Asset Pipeline skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-performance | Original Three.js Performance skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-postprocessing | Original Three.js Post-Processing skill imported from CloudAI-X/threejs-skills (targets r186) |
| threejs-shaders | Original Three.js Shaders skill imported from CloudAI-X/threejs-skills (targets r186) |
| gsap-timeline | Original GSAP Timeline specialist skill imported from the supplied skill pack |
| lighting-and-lookdev | Materials, lighting, and visual treatment |
| audio-and-compositing | Composes scenes and renders the final video with Remotion |
| quality-control | Technical, visual, continuity, audio, and delivery checks |

## External dependencies and optional skills

The Sculta and Shot Director skill instructions are bundled in this repository. The Sculta runtime/MCP server and the Three.js, GSAP and Remotion runtime packages must still be available in the target environment. This repository does not bundle those executables or packages.

The blocky-story and viral-animated-shorts-3d adapters are bundled local skills. Style Sampling is also bundled as an optional helper; Reverse Any Video, Still-to-Film, HyperFrames and Three.js exporters should be used only when their actual skill files and dependencies are present. Read their instructions and validate their outputs.

The agent must not assume a listed external skill is available, and must not invent invocation commands, classes, APIs, or output formats. See `docs/external-skill-integration.md`.

Blender and Blender Python are excluded from this workflow.



## How imported specialists fit the production departments

The imported packages are routed by `docs/skill-integration-matrix.md`. Use `docs/department-structure.md` for department ownership and outputs. The root `instructions.md` defines precedence and the no-Blender constraints. The imported specialist table below records provenance; it is not an instruction to load every package for every job.

<!-- BEGIN AUTO-IMPORTED SKILLS -->
## Imported skill packages

| Skill | Source | Files |
|---|---|---:|
| `3d-asset-production` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/3d-craft/3d-asset-production) | 3 |
| `cinematic-shot-direction` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/cinematic-shot-direction) | 1 |
| `editing-montage` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/post-production/editing-montage) | 1 |
| `generated-media-qa` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/governance-delivery/generated-media-qa) | 3 |
| `gsap-core` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-core) | 1 |
| `gsap-frameworks` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-frameworks) | 1 |
| `gsap-performance` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-performance) | 1 |
| `gsap-plugins` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-plugins) | 1 |
| `gsap-react` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-react) | 1 |
| `gsap-scrolltrigger` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-scrolltrigger) | 1 |
| `gsap-timeline` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-timeline) | 1 |
| `gsap-utils` | [greensock/gsap-skills@aed9cfd32777](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-utils) | 1 |
| `lighting-direction` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/lighting-direction) | 1 |
| `music-supervision-scoring` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/audio-craft/music-supervision-scoring) | 1 |
| `performance-direction` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/performance-direction) | 1 |
| `production-design-direction` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/production-design-direction) | 1 |
| `remotion-best-practices` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-best-practices) | 130 |
| `remotion-captions` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-captions) | 6 |
| `remotion-create` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-create) | 5 |
| `remotion-docs` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-docs) | 3 |
| `remotion-elements` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-elements) | 3 |
| `remotion-interactivity` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-interactivity) | 5 |
| `remotion-license` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-license) | 3 |
| `remotion-maps` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-maps) | 21 |
| `remotion-markup` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-markup) | 57 |
| `remotion-multimedia` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-multimedia) | 6 |
| `remotion-render` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-render) | 5 |
| `remotion-saas` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-saas) | 6 |
| `remotion-studio` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-studio) | 4 |
| `remotion-upgrade` | [remotion-dev/skills@f5a5c35113cc](https://github.com/remotion-dev/skills/tree/f5a5c35113cc558a1cadb5c2c1201adbdba368e3/skills/remotion-upgrade) | 3 |
| `sound-design-foley` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/audio-craft/sound-design-foley) | 1 |
| `storyboard-previsualization` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/storyboard-previsualization) | 1 |
| `threejs-animation` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-animation) | 1 |
| `threejs-asset-pipeline` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-asset-pipeline) | 1 |
| `threejs-fundamentals` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-fundamentals) | 1 |
| `threejs-geometry` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-geometry) | 1 |
| `threejs-interaction` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-interaction) | 1 |
| `threejs-lighting` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-lighting) | 1 |
| `threejs-loaders` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-loaders) | 1 |
| `threejs-materials` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-materials) | 1 |
| `threejs-performance` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-performance) | 1 |
| `threejs-postprocessing` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-postprocessing) | 1 |
| `threejs-react-three-fiber` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-react-three-fiber) | 1 |
| `threejs-scene-composition` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/runtime-assembly/threejs-scene-composition) | 1 |
| `threejs-shaders` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-shaders) | 1 |
| `threejs-textures` | [CloudAI-X/threejs-skills@0e181866f095](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-textures) | 1 |
| `visual-style-direction` | [calesthio/generative-media-skills@8c85352d5d75](https://github.com/calesthio/generative-media-skills/tree/8c85352d5d75d4dcbe58480bd138e37b9742bab1/skills/production/creative-direction/visual-style-direction) | 1 |
<!-- END AUTO-IMPORTED SKILLS -->

## Character production system

Project workspaces include `characters/_template/character.json`. Copy and adapt it for each recurring character, register the definition in `production/character-registry.json`, and validate with `python tools/validate_characters.py projects/<project-id>`. See `docs/character-system.md`. Metadata validation does not replace runtime rig/import/visual tests.

## Production task orchestration

The `animation-orchestrator` skill defines the coordinator role. The executable task-graph helper is `tools/production_orchestrator.py`; its lifecycle and state contract are documented in `docs/production-orchestrator.md`. Initialize `production/state.json` from `templates/production-state.example.json`. The helper validates dependencies and reports task readiness; it does not execute external tools.

## Asset integration system

Use the asset-integration skill and docs/asset-integration.md for Sculta-to-Three.js exports. Generated workspaces include production/asset-manifest.json. Validate exported GLB files with python tools/validate_assets.py projects/<project-id>. A metadata/GLB pass is not a substitute for an actual Three.js import and visual inspection.

## Three.js to Remotion render bridge

Generated projects include a Remotion/Three.js starter in src/remotion/. Use the threejs-remotion-bridge skill and docs/render-bridge.md. The bridge uses @remotion/three ThreeCanvas and frame-derived animation. Validate its static contract with python tools/validate_render_bridge.py projects/<project-id>; then separately test the installed runtime and repeatable frame renders. Static validation does not prove runtime compatibility.

## Reusable animation library

Generated projects include a frame-sampled animation package under src/animation/: procedural StickFigure, stable JointPose types, and idle/walk/run/wave/point/react clips. Use the animation-library skill and docs/animation-library.md. The sampler is deterministic; visual quality and runtime compatibility still require actual Remotion previews.
\n| visual-qa | Reviews rendered frames and motion, records evidence and gates release |\n