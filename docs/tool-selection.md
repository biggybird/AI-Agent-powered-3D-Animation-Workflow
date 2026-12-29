# Tool Discovery and Selection

## Required preferred pipeline

The project's intended 3D cartoon workflow is:

```text
Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → MP4
```

Blender and Blender Python are explicitly excluded. Do not route tasks through Blender even if it happens to be installed.

| Stage | Preferred tool/skill | Verify before use |
|---|---|---|
| Character creation | Sculta | Installed skill instructions, supported outputs, rig/export capability |
| 3D world and scenes | Three.js | Runtime, packages, loaders, renderer, project conventions |
| Cinematography | Shot Director | Installed skill instructions, input/output contract, camera-plan format |
| Animation | GSAP + Three.js | GSAP version, supported character controls, deterministic timeline seeking |
| Composition and export | Remotion | Version, Three.js integration, frame-based rendering, MP4 export |
| Optional media checks | FFmpeg or equivalent | Availability and media-probe/encode support |

## Discovery procedure

1. Inspect installed agent skills and read the actual skill instructions.
2. Inspect commands, package manifests, versions, APIs, examples, and runtime constraints.
3. Test Sculta export with a small character asset.
4. Test importing that exact export into Three.js.
5. Test Shot Director output and map it to a Three.js camera.
6. Test a short GSAP timeline and confirm deterministic seeking.
7. Test a minimal Three.js scene inside Remotion and render a few frames.
8. Record verified results, exact versions, formats, commands, and limitations in `production/tool-inventory.md`.

Do not infer compatibility from tool names. Do not invent a command or claim an integration works without a test.

## Supporting skills

Style Sampling, Reverse Any Video, Still-to-Film, Viral Animated Shorts 3D, Hyperframes, and Three.js exporters are optional. Use only when installed and relevant. Read their instructions and validate their outputs before integrating them.

## Missing tools and fallbacks

Prefer already-installed tools and skills. If a preferred stage is unavailable or a handoff fails, stop at that boundary, document the blocker, and explain the options. Do not silently substitute a different pipeline or install dependencies. Ask the user before installing or making a material workflow change.

A fallback must preserve the required output properties. A compositor is not a substitute for a modeler, and a still-image generator is not automatically a character rigging system.
