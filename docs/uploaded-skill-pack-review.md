# Uploaded Skill Pack Review

## Selection principle

The uploaded `.agents.zip` contains many specialist skills. This repository is intentionally not copying every folder wholesale: the core pipeline already has project-specific Three.js, GSAP and Remotion adapters. Duplicating every generic skill would create competing instructions and dangling reference links. The selected local skills should remain the source of truth for this project's no-Blender pipeline.

## Included or already bundled

| Skill | Status | Why it is included |
|---|---|---|
| Sculta | Bundled at `.agents/skills/sculta/` | Core procedural asset tool instructions; includes the important limitation that Sculta is not a rigging/animation system |
| Shot Director | Bundled at `.agents/skills/shot-director/` | Core cinematography planning and shot review |
| Shot Direction | Project adapter | Converts approved Shot Director plans into this project's Three.js camera implementation |
| 3D Cartoon Video Workflow | Bundled at `.agents/skills/3d-cartoon-video-workflow/` | The complete no-Blender production pipeline |
| Blocky Story Animation | Adapted at `.agents/skills/blocky-story-animation/` | Imports the useful story gates, character sheets, expressive acting, camera tracking and QA practices from the supplied blocky-avatar package |
| Viral Animated Shorts 3D | Adapted at `.agents/skills/viral-animated-shorts-3d/` | Particularly relevant to 2D characters in 3D worlds, short-form pacing and measurable visual QA |
| Style Sampling | Bundled at `.agents/skills/style-sampling/` | Optional visual reference/template workflow |
| Three.js scene building, GSAP animation, Remotion compositing | Existing project skills | Already describe this repository's tool handoffs and acceptance checks |

## Relevant skills not copied as separate generic folders

The uploaded pack also contains broad Three.js, GSAP and Remotion specialist skills. Their topics are useful, but the existing project adapters and the no-Blender workflow already cover the critical handoffs. Keep the generic skills as optional source references rather than creating duplicate local copies that may disagree with the project-specific instructions.

Potentially useful on-demand topics:
- Three.js fundamentals, animation, geometry, materials, loaders, lighting, asset pipeline and performance.
- GSAP core, timelines, utilities and performance.
- Remotion create, markup, rendering, multimedia, captions and Studio.

Add one of these as a separate local skill only when a project actually needs its deeper specialist workflow and its full reference files can be bundled consistently.

## Optional or situational

- **Reverse Any Video:** use only for permitted reference clips and broad structural analysis.
- **Still-to-Film:** useful for parallax/depth animation from stills, but the source skill includes an optional Blender route. Any adaptation here must explicitly remove Blender.
- **HyperFrames / HyperFrames CLI / registry:** potentially useful for HTML-based composition and reusable blocks, but not required by the core pipeline. Verify CLI availability, version, license/plan and any credit usage before invoking.
- **Three.js React Three Fiber:** use only if the project chooses React Three Fiber. The current workflow can use plain Three.js.
- **Three.js physics, WebXR, shaders and post-processing:** task-specific additions, not default dependencies.
- **Maps, SaaS, Figma, frontend-design and unrelated skills:** not part of the animation core.

## Roblox-style package decision

See [Roblox-style skill audit](roblox-style-skill-audit.md). The package is a custom Three.js + Remotion blocky-story renderer, not a Roblox Studio plugin. Its strongest production methods were adapted without importing its separate engine or unverified sound assets.

## Safety and provenance

- Do not download or reuse reference videos unless the user provides them or their use is permitted.
- Do not copy sample stories, characters or distinctive protected designs.
- Verify licenses and attribution before reusing bundled sounds, fonts, models or other media.
- Do not silently invoke paid, credit-consuming or telemetry-enabled services.
- Never claim a skill or runtime works until the actual environment has been tested.
