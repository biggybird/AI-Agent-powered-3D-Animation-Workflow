# Tool Discovery and Selection

## Required preferred pipeline

The project's intended 3D cartoon workflow is:

```text
Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → MP4
```

Blender and Blender Python are explicitly excluded. Do not route tasks through Blender even if it happens to be installed.

| Stage | Preferred tool/skill | Verify before use |
|---|---|---|
| Character creation | Installed Sculta skill/tool | Actual installation, instructions, invocation method, supported outputs, rig/export capability |
| 3D world and scenes | Three.js | Runtime, packages, loaders, renderer, project conventions |
| Cinematography | Installed Shot Director skill | Actual installation, instructions, invocation method, input/output contract, camera-plan format |
| Animation | GSAP + Three.js | GSAP version, supported character controls, deterministic timeline seeking |
| Composition and export | Remotion | Version, Three.js integration, frame-based rendering, MP4 export |
| Optional media checks | FFmpeg or equivalent | Availability and media-probe/encode support |

## Repository adapters are not external tools

The `.agents/skills/` directory contains bundled specialist instructions and project adapters. Sculta and Shot Director skill instructions are included locally. The Sculta runtime/MCP server and Three.js, GSAP and Remotion packages are still external dependencies.

For example, `.agents/skills/shot-director/SKILL.md` is the bundled Shot Director skill, while `.agents/skills/shot-direction/SKILL.md` is the project adapter that translates its approved plan into Three.js camera behavior.

The local `.agents/skills/blocky-story-animation/` adapter contains transferable ideas from the supplied Roblox-style package. Other optional helpers (Style Sampling, Reverse Any Video, Still-to-Film, Viral Animated Shorts 3D, HyperFrames and Three.js exporters) should be used only when their actual skill files and dependencies are available.

## Discovery procedure

1. Inspect repository skills under `.agents/skills/`.
2. Use the target agent's documented skill/tool discovery mechanism to inspect installed external skills.
3. Match each external skill to a workflow stage. Do not infer equivalence from a similar name alone.
4. Read the full external skill instructions and referenced examples.
5. Record its exact name, availability, invocation method, input requirements, output format, version (if applicable), and limitations in `production/tool-inventory.md`.
6. Test Sculta export with a small character asset.
7. Test importing that exact export into Three.js.
8. Invoke Shot Director using its documented interface, preserve its real output, and map an approved shot to a Three.js camera.
9. Test a short GSAP timeline and confirm deterministic seeking.
10. Test a minimal Three.js scene inside Remotion and render a few frames.
11. Record verified results, exact versions, formats, commands, and limitations.

Do not infer compatibility from tool names. Do not invent a command, class, API, or output schema. Examples in this repository are guidance for the handoff, not claims about an external skill's actual interface.

## Missing tools and fallbacks

Prefer already-installed tools and skills. If a preferred stage is unavailable or a handoff fails, stop at that boundary, document the blocker, and explain the options. Do not silently substitute a different pipeline or install dependencies. Ask the user before installing or making a material workflow change.

A fallback must preserve the required output properties. A compositor is not a substitute for a modeler, and a still-image generator is not automatically a character rigging system.
