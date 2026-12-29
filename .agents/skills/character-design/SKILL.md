---
name: character-design
description: Creates reusable 3D cartoon characters with Sculta and prepares verified assets for Three.js.
---

# Character Design with Sculta

## Purpose
Create the canonical character design, use Sculta for static character geometry where it fits, and route rigged/animated characters through a separately verified external workflow.

## Inputs
Approved story and character brief, style pack, visual references, and installed Sculta skill/tool documentation.

## Procedure
1. Assign a stable character ID and define its story role.
2. Write the canonical design: silhouette, proportions, face, palette, materials, distinctive features, and approved variants.
3. Inspect the installed Sculta instructions and examples before use.
4. Create static geometry with Sculta, or obtain the rigged character from a separately verified permitted workflow when a rig/skin/animation is required. Do not claim Sculta rigging and do not invent tool commands.
5. Inspect the result and determine what geometry, materials, textures, rigging, and animation controls are actually present.
6. Verify the export formats Sculta supports.
7. Select a Three.js loader only after confirming format compatibility.
8. Export source and runtime assets to `characters/<character-id>/`.
9. Save machine-readable properties in `character.json` and continuity rules in `identity.md`.
10. Preserve a canonical source asset. Record revisions as explicit variants rather than silently replacing approved designs.
11. Record the asset route and provenance in `production/asset-manifest.json`: `sculta-generated` for static Sculta geometry (unrigged, with source_file), or `external-import` for a rigged import with creator, license, capabilities and clip names. Validate with `python tools/validate_assets.py projects/<project-id>`.

## Canonical character contract

Use `templates/character-template.json` as the starting definition. Each character gets one stable lowercase kebab-case ID and one canonical file at `characters/<character-id>/character.json`. Register it in `production/character-registry.json` using the ID, display name and project-relative definition path.

For every character, define:
- Visual invariants: silhouette, proportions, palette, face style and distinctive features.
- Rig contract: rig type, coordinate space, root control, named controls and explicitly unsupported features.
- Continuity anchors: canonical scale, ground contact, screen orientation and allowed variations.
- Expression and action vocabularies with stable IDs and descriptions.
- Source, export and reference paths. Only list files that actually exist.

For 2D-vector-in-3D characters, keep the local character rig separate from the Three.js world transform. Do not assume Sculta supplies a 2D rig or skeletal animation. Verify the chosen SVG/Canvas implementation and Three.js integration in the target project.

Before asset/animation handoff, run `python tools/validate_characters.py projects/<project-id>`. A pass validates metadata and paths only; it does not prove visual quality, rig functionality or runtime import. Those need separate preview tests.

Read `docs/character-system.md` for continuity and handoff rules.

## Outputs
Sculta source/project if available, exported 3D asset, character profile, identity notes, and verified import instructions.

## Acceptance checks
- [ ] Character matches the approved design.
- [ ] Stable identity and proportions are documented.
- [ ] Actual export format is recorded.
- [ ] Three.js compatibility is tested, not assumed.
- [ ] Unsupported rigging or facial features are clearly disclosed.
- [ ] Asset provenance and rig capabilities are recorded and match the actual GLB.
