# AI-Agent-powered-3D-Animation-Workflow

A beginner-friendly, agent-operated workflow for producing 3D cartoon videos through reusable skills, code-driven scene building, shot direction, animation timelines, and video composition.

**Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → MP4**

This repository contains workflow instructions, modular repository skills/adapters, style packs, templates, and examples. It is not a standalone animation application and does not bundle an AI model, the Sculta executable/MCP server, Three.js, GSAP, Remotion, or a renderer.

## The production pipeline

1. **Sculta:** follow the bundled Sculta skill instructions; verify that the Sculta executable/MCP server is available, then create and validate supported 3D assets.
2. **Three.js:** build the 3D world, import characters, create props, materials, lighting, and scenes.
3. **Shot Director:** use the bundled Shot Director skill to plan camera angles, framing, movement, and transitions; implement the approved plan in Three.js.
4. **GSAP + Three.js:** animate supported character controls, props, and cameras with reusable timelines.
5. **Remotion:** assemble shots, audio, titles, and transitions; render the final MP4.

**Blender and Blender Python are not part of this workflow.** The agent should operate programmatically wherever possible, so beginners do not need to perform routine application clicks.

## Repository skills vs. installed skills

The files under `.agents/skills/` include actual bundled skill instructions as well as project-specific adapters.

For example:
- `shot-director/` contains the actual Shot Director skill.
- `shot-direction/` is the project adapter that applies Shot Director output to Three.js.
- `sculta/` contains Sculta skill instructions. The Sculta executable/MCP server remains an external runtime dependency.
- `3d-cartoon-video-workflow/` contains the no-Blender end-to-end production method.
- `blocky-story-animation/` adapts useful ideas from the supplied Roblox-style story-video package to this project's Three.js pipeline.
- `viral-animated-shorts-3d/` supports original 2D-character-in-3D short videos and visual QA.
- `universal-video-reference-analysis/` analyzes accessible video files and public URLs into a timestamped production blueprint. It cannot access every website or private/restricted video.

Read bundled skills directly from `.agents/skills/`. These are instructions, not bundled executables or runtime packages. See [External skill integration](docs/external-skill-integration.md), the [uploaded skill-pack review](docs/uploaded-skill-pack-review.md), the [Shot Director example](docs/shot-director-example.md), and the [Roblox-style skill audit](docs/roblox-style-skill-audit.md).

## Department structure

Production is organized into five production departments, followed by a cross-department QA and delivery gate (six departments in total):

1. **Creative:** story development, brainstorming, character design, viral shorts.
2. **Asset:** Sculta, Three.js fundamentals, geometry, materials, loaders, asset pipeline.
3. **Cinematography:** Shot Director, shot direction, camera planning, continuity.
4. **Animation:** GSAP Core, GSAP Timeline, Three.js animation, character actions.
5. **Post-production:** Remotion, captions, audio, rendering. HyperFrames is optional.
6. **QA & delivery:** visual QA, render verification, technical checks and final packaging.

The department plan and required outputs are documented in [Department structure](docs/department-structure.md). Original specialist skill packages must be copied with their supporting files intact. Project orchestrators/adapters must be labelled separately and must never masquerade as imported skills.

## What it does

- Turns a natural-language idea into a brief, script, storyboard, and shot list.
- Inspects installed skills and tools before production.
- Maintains reusable character identities and continuity.
- Validates Sculta GLB exports and Three.js asset handoffs through a canonical manifest.
- Builds reusable 3D environments and scene components.
- Directs cameras and coordinates animation.
- Renders previews, inspects results, and performs quality checks.
- Packages final video, editable source, reusable assets, and production documentation.

## Quick start

1. Clone or download this repository.
2. Open it in a compatible AI agent that can read project files and discover installed skills.
3. Ask the agent to read `instructions.md` and the relevant files under `.agents/skills/`.
4. Give it an animation brief.
5. Read the bundled Sculta and Shot Director skills, verify the actual Sculta executable/MCP server and project packages, then test each handoff.
6. Review the character and preview approval checkpoints.
7. Let it render and verify the final video.

Example prompt:

> Create a 20-second 3D cartoon short about a tiny robot discovering a glowing garden. Use 16:9 framing at 30 FPS. Follow this repository's Sculta, Three.js, Shot Director, GSAP, and Remotion workflow. Read the bundled Sculta and Shot Director instructions, then verify the Sculta runtime and rendering dependencies. Do not use Blender. Test asset/render handoffs before production. Ask me to approve the character design and first preview. Deliver the final MP4 and editable source.

## Beginner-first operation

The agent should use scripts, code, and command-line workflows wherever practical. It should explain errors and technical decisions in simple language, avoid asking the user to click around in 3D applications, and ask permission before installing dependencies or changing the pipeline.

## Agent compatibility

`instructions.md` is the universal source of truth. Skills use the `SKILL.md` convention under `.agents/skills/`. Agent products have different discovery rules, so do not assume this folder is automatically loaded in every environment. See `docs/agent-compatibility.md`.

## Tool handoffs and limitations

The workflow's preferred tools are not guaranteed to be installed. Sculta export formats, Three.js loaders, Shot Director output, GSAP rig controls, and Remotion rendering integration must be verified in the target environment. Never claim a handoff works until it has been tested.

The repository also bundles blocky-story and viral-animated-shorts-3d adapters. Optional reference-analysis and composition skills such as Style Sampling, Reverse Any Video, Still-to-Film, HyperFrames, and Three.js exporters should be used only when their skill files and dependencies are available.

## Repository layout

```text
instructions.md
.agents/skills/
styles/
adapters/
templates/
examples/
docs/
```

## Project output

Projects should preserve the final MP4, editable Three.js and Remotion source, character source/exports where permitted, reusable environments and props, configuration, storyboard, shot list, dependencies, reproduction notes, and QA report.

## Status

This repository bundles workflow and specialist skill instructions. Sculta's runtime and the Three.js, GSAP and Remotion packages remain environment dependencies; verify their availability and end-to-end compatibility in each target agent environment.

## Contributing

See `CONTRIBUTING.md`. Keep skills focused, document inputs and outputs, avoid unverified assumptions, and include acceptance checks.

## License

MIT. See `LICENSE`.

## Create a project workspace

Generate a structured project folder from the canonical templates:

```bash
python tools/create_project.py --name robot-space-garden --title "Robot in the Space Garden" --description "A tiny robot discovers a glowing garden." --style stickman-3d-world --duration 45
```

See [Project generator documentation](docs/project-generator.md). The generator creates configuration, planning documents, registries, folders and the initial task graph; it does not create assets, install tools or render video.

## Preflight and workflow enforcement

Before production, run the repository and project preflight checks:

```bash
python tools/preflight.py --project projects/<project-id>
```

The production orchestrator enforces the task graph instead of trusting prose status: `start` moves a ready task to in-progress, `approve` records required checkpoints, `complete` records output evidence with SHA-256 hashes or directory file counts, and `verify` detects missing or changed artifacts. See [Preflight](docs/preflight.md), [Production orchestrator contract](docs/production-orchestrator.md) and [Stage handoff contracts](docs/stage-contracts.md).

## Asset integration

The handoff into Three.js uses self-contained GLB exports, a schema-version-2 asset manifest with required provenance and rig capability fields, and structural validation. Sculta is limited to static geometry; rigged characters follow the documented generic external import route. See [Asset integration](docs/asset-integration.md) and the bundled asset-integration skill. Structural validation does not replace a real Three.js import test.

## Deterministic Three.js and Remotion bridge

New project workspaces include a frame-driven ThreeCanvas starter under src/remotion/. It uses the official @remotion/three integration, includes a GLTFLoader example and has a static validator. See [Render bridge documentation](docs/render-bridge.md) and the threejs-remotion-bridge skill. The scaffold does not install dependencies or prove runtime rendering; test the actual Remotion environment and repeat diagnostic frames before treating the bridge as production-ready.

## Multi-format video rendering

Generated projects can render the same animation as landscape (1920×1080), portrait/Reels (1080×1920), and square (1080×1080) MP4s. By default, `npm run render:all` produces landscape and portrait versions. Add `1:1` when square output is needed: `npm run render:all -- 16:9,9:16,1:1`. Each format is registered as a Remotion composition and written as a separate file under `renders/final/`. See [Render bridge documentation](docs/render-bridge.md) for details and framing limitations.

## Reusable animation library

Generated workspaces include frame-sampled character clips, procedural expressions and camera moves under src/animation/. The starter focuses on 2D stick figures in a 3D world and includes idle, walk, run, wave, point, react, push-in, pan-left and crane-up. See [Animation library docs](docs/animation-library.md). Static checks do not replace a real Remotion preview and visual inspection.

## Visual QA

The project generator seeds a schema-version-2 visual QA report. After final renders exist, use `tools/make_diagnostics.py` to extract diagnostic frames, a contact sheet and manifest, then run `tools/qa_checks.py` to record probe metadata, configured-format coverage, sampled blank-frame detection, asset-file checks and repeat-render decoded-frame determinism. Record actual frame/motion review and the human verdict, then run `tools/validate_visual_qa.py`; the production orchestrator blocks `qa-delivery` completion unless the validator exits 0. See [Visual QA guide](docs/visual-qa.md).

## End-to-end demo

Generate the reproducible Glowing Orb demo workspace:

~~~bash
python tools/create_demo.py --projects-dir projects
~~~

The demo composes the bundled procedural stick figure and frame-sampled idle, walk, react, point and wave clips in a Three.js world, then registers the scene as a 10-second Remotion composition. Follow examples/glowing-orb-demo/README.md for the story beats and render commands. The repository provides source and static validation; a real MP4 still requires the approved runtime dependencies and actual render/visual QA.
