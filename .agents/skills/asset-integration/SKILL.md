---
name: asset-integration
description: Moves Sculta exports into a Three.js project through a validated GLB manifest, real GLTFLoader tests, and documented scale, axis and material checks.
---

# Sculta to Three.js Asset Integration

## Purpose

Make every asset handoff traceable and testable. Use GLB as the primary interchange format. Sculta documents Z-up coordinates and default meters; glTF runtime assets must be Y-up and meters. Verify what the installed exporter actually writes.

## Inputs

Approved asset design and stable ID, Sculta source, installed Sculta runtime, target Three.js project and pinned runtime version, and templates/asset-manifest.example.json.

## Procedure

1. Inspect local Sculta documentation and confirm the actual export command or MCP tool schema. Never invent an invocation.
2. Preserve editable Sculta source under assets/<asset-id>/source/.
3. Export a self-contained .glb to assets/<asset-id>/exports/. Bundle textures and buffers where supported.
4. Inspect GLB header/version and verify glTF JSON declares version 2.0.
5. Register source/export paths, role, provenance (origin, creator, license, source_url), capabilities (rigged, skinned, animated, animation_clips), source/export axes, meters, scale, expected mesh/material counts and current status in production/asset-manifest.json. Sculta-generated entries must stay unrigged and include source_file.
6. Run python tools/validate_assets.py projects/<project-id>.
7. In the actual Three.js application, load with GLTFLoader from the same pinned Three.js release.
8. Measure imported bounds and inspect origin, pivot, orientation, ground contact, hierarchy, mesh count, materials, textures and animation clips.
9. Correct only the affected asset or export adapter. Never apply a blanket axis rotation or scale without evidence.
10. Capture a preview and record Three.js version, loader, test scene and result in the manifest.
11. Advance to import-tested only after successful runtime load and visual check. Advance to approved only after the asset approval gate.

## Rigged character boundary

A GLB may be static or animated. Do not treat GLB export as proof of a working character rig. The repository's Sculta skill currently documents static geometry only and explicitly excludes skeletal animation and skinning. Sculta-generated assets must keep capabilities rigged/skinned/animated false and keep an editable source_file; the manifest validator enforces this. For animatable characters, follow the generic external rigged-character route in `docs/asset-integration.md` and `templates/asset-manifest.rigged-character.example.json`: obtain a separately verified skinned GLB, preserve rig/source provenance and license, declare capabilities and exact clip names, verify its skin and clips with GLTFLoader, clone skinned instances with SkeletonUtils, and seek AnimationMixer to absolute Remotion time (`frame / fps`). The Khronos Fox test in `docs/character-integration-test.md` is one reference runtime fixture, not the only allowed source.

## Outputs

Editable source where applicable, self-contained GLB, updated manifest with provenance and capabilities, validator report, actual Three.js import evidence, preview and known limitations.

## Acceptance checks

- [ ] Stable unique asset ID.
- [ ] Source and export paths exist inside project.
- [ ] GLB v2 structure and embedded dependencies validate.
- [ ] Export axis and meter units are recorded.
- [ ] Mesh/material expectations are satisfied.
- [ ] Provenance (origin, creator, license) and capabilities (rigged/skinned/animated/clips) are recorded and match the GLB.
- [ ] Sculta-generated assets are unrigged and include the editable source file.
- [ ] Actual pinned Three.js GLTFLoader succeeds.
- [ ] Scale, orientation, pivot and appearance inspected.
- [ ] Runtime evidence recorded before marking import-tested.
