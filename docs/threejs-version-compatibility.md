# Three.js runtime compatibility policy

## Current repository runtime baseline

The starter runtime template currently pins these packages:

| Package | Pinned version |
|---|---:|
| `three` | `0.171.0` (r171) |
| `@types/three` | `0.171.0` |
| `@react-three/fiber` | `9.1.2` |
| `react` / `react-dom` | `19.0.0` |
| `@remotion/three`, `@remotion/cli`, `remotion` | `4.0.552` |

This table describes the repository's starter template, not every generated or user-owned project. Always inspect the actual project's package manifest and lockfile before writing code or changing dependencies.

## Imported skill revisions

The imported Three.js specialist skills are not all written for the starter runtime:

- `threejs-fundamentals` and `threejs-geometry` target r188.
- The imported materials, textures, lighting, animation, loaders, asset-pipeline, performance, postprocessing, shaders, and React Three Fiber skills target r186 (the R3F skill also documents Fiber 9.8 and Drei 10.7).

Treat these files as specialist references, not as proof that every example is compatible with r171. Do not copy version-specific APIs into the starter without checking the installed revision.

## Required agent procedure

1. Read the target project's `package.json` and lockfile. Record exact versions of `three`, `@types/three`, React, React DOM, `@react-three/fiber`, Remotion, and `@remotion/three`.
2. Treat the project's installed package versions as authoritative. Do not upgrade or install packages unless the project owner approves.
3. When using an imported Three.js skill, identify the revision stated by that skill. Check every version-sensitive API, addon import, renderer option, and example against the target revision's installed types and documentation.
4. Prefer APIs that exist in the target runtime. If a skill example depends on a newer API, adapt it to the installed version or clearly report that the feature requires an approved upgrade.
5. Keep `three` and `@types/three` aligned. Verify React, Fiber, Three.js, and Remotion integration compatibility as a complete set; matching major numbers alone is not sufficient evidence.
6. Do not introduce WebGPU, TSL, or newer addon APIs into the WebGL Remotion starter merely because an imported skill demonstrates them. Confirm support in the target version and in the actual Remotion renderer path first.
7. After a dependency change, update the lockfile and run the bridge validators, composition discovery, a real render, and visual inspection. A static check alone does not establish runtime compatibility.

## Upgrade policy

Do not automatically raise the starter from r171 to r186/r188 just to match imported skill content. An upgrade is a separate dependency decision. Before proposing one, inspect Three.js migration notes for every crossed revision, check the exact peer dependency ranges for React Three Fiber and Remotion integration, identify changed or removed APIs in the starter, then run the full render and visual QA gates.

Until an upgrade is approved and tested, r171 remains the starter runtime baseline. Newer specialist skill content must be adapted to that baseline rather than silently changing it.

## Evidence boundary

The package manifest proves the pinned versions only. It does not prove that every imported skill example works on those versions, nor that every GLB, addon, shader, or renderer feature is compatible. Record actual test commands and results in the project's tool inventory and render-bridge report.
