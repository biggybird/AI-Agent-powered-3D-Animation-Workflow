# Skill Catalog

The root `instructions.md` defines the workflow. The repository's skills are agent instructions/adapters, not bundled external tools. The orchestrator coordinates this preferred chain:

`Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion`

| Repository skill | Responsibility |
|---|---|
| animation-orchestrator | Coordinates the full pipeline, discovers external dependencies, manages approvals, and delivers the project |
| story-development | Story, script, beats, and scene breakdown |
| character-design | Guides the agent in discovering and using the separately installed Sculta skill |
| asset-and-environment | Plans reusable props and environments |
| 3d-scene-building | Builds the 3D world and imports character assets with Three.js |
| shot-direction | Project adapter that invokes the bundled `shot-director` skill and translates its approved output into Three.js camera behavior |
| shot-director | Bundled cinematography skill: shot structure, camera language, movement, timing, continuity, and shot review |
| style-sampling | Bundled HyperFrames style-template workflow; use only when the user requests it and its dependencies/plan are available |
| animation | Animates supported characters, props, and cameras with GSAP + Three.js |
| lighting-and-lookdev | Materials, lighting, and visual treatment |
| audio-and-compositing | Composes scenes and renders the final video with Remotion |
| quality-control | Technical, visual, continuity, audio, and delivery checks |

## External dependencies and optional skills

Sculta and Shot Director must be installed in the target agent environment. Three.js, GSAP, and Remotion must be available in the project runtime. This repository does not bundle them.

Style Sampling, Reverse Any Video, Still-to-Film, Viral Animated Shorts 3D, Hyperframes, and Three.js exporters are optional external helpers. Discover each one before use. Read its actual instructions and validate its outputs.

The agent must not assume a listed external skill is available, and must not invent invocation commands, classes, APIs, or output formats. See `docs/external-skill-integration.md`.

Blender and Blender Python are excluded from this workflow.
