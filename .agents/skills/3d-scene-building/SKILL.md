---
name: 3d-scene-building
description: Builds 3D scenes from approved shot plans using suitable verified tools.
---

# 3D Scene Building

## Purpose
Assemble reusable assets into renderable scenes.

## Inputs
Shot plans, character and asset manifests, style pack, project configuration, and tool inventory.

## Procedure
1. Select a scene implementation based on verified capabilities.
2. Establish units, coordinate conventions, and asset-loading rules.
3. Load canonical assets by stable ID.
4. Build geometry, materials, lights, and cameras.
5. Keep scene source modular and IDs stable.
6. Add deterministic setup where practical.
7. Render a minimal preview and validate asset loading.
8. Document renderer-specific dependencies.

## Outputs
Scene source, scene metadata, preview render, and dependency notes.

## Acceptance checks
- [ ] Scene builds or loads successfully.
- [ ] Required assets resolve.
- [ ] Camera and lighting are configured.
- [ ] Scene is reproducible from documented inputs.
