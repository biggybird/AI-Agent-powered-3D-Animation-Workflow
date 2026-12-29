---
name: 3d-scene-building
description: Builds the cartoon environment and assembles Sculta character assets in Three.js.
---

# Three.js World Building

## Purpose
Create the 3D world, reusable scene components, lighting, and camera-ready layouts using Three.js. This is the primary scene-building stage.

## Inputs
Approved character exports, story, storyboard, asset manifest, style pack, project configuration, and verified Three.js runtime.

## Procedure
1. Inspect the installed Three.js setup, project conventions, package versions, and available loaders.
2. Confirm character export formats and load them with a verified Three.js loader.
3. Establish scene units, coordinate conventions, object naming, and asset path rules.
4. Build geometry, environments, props, and reusable scene components.
5. Add materials, textures, lighting, shadows, and initial cameras.
6. Add physics or collision behavior only if required and supported by installed tools.
7. Keep each scene modular and deterministic where practical.
8. Create a minimal render/test frame before building all scenes.
9. Expose camera and object controls needed by Shot Director and GSAP.
10. Record source paths, dependencies, and asset handoff details.

Do not use Blender or Blender Python.

## Outputs
Three.js scene source, reusable environment/prop modules, asset-loading code, scene metadata, and preview frames.

## Acceptance checks
- [ ] Scene runs in the verified environment.
- [ ] Sculta character assets load correctly.
- [ ] Geometry, materials, lighting, and shadows are checked.
- [ ] Stable object IDs and paths are used.
- [ ] Camera and animation interfaces are available to downstream stages.
