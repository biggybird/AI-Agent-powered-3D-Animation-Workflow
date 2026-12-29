---
name: character-design
description: Creates reusable 3D cartoon characters with Sculta and prepares verified assets for Three.js.
---

# Character Design with Sculta

## Purpose
Create the canonical character design and use Sculta to generate or prepare the 3D character asset.

## Inputs
Approved story and character brief, style pack, visual references, and installed Sculta skill/tool documentation.

## Procedure
1. Assign a stable character ID and define its story role.
2. Write the canonical design: silhouette, proportions, face, palette, materials, distinctive features, and approved variants.
3. Inspect the installed Sculta instructions and examples before use.
4. Create the character with Sculta. Do not invent tool commands or assume unsupported features.
5. Inspect the result and determine what geometry, materials, textures, rigging, and animation controls are actually present.
6. Verify the export formats Sculta supports.
7. Select a Three.js loader only after confirming format compatibility.
8. Export source and runtime assets to `characters/<character-id>/`.
9. Save machine-readable properties in `character.json` and continuity rules in `identity.md`.
10. Preserve a canonical source asset. Record revisions as explicit variants rather than silently replacing approved designs.

## Outputs
Sculta source/project if available, exported 3D asset, character profile, identity notes, and verified import instructions.

## Acceptance checks
- [ ] Character matches the approved design.
- [ ] Stable identity and proportions are documented.
- [ ] Actual export format is recorded.
- [ ] Three.js compatibility is tested, not assumed.
- [ ] Unsupported rigging or facial features are clearly disclosed.
