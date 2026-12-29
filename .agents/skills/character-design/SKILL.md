---
name: character-design
description: Creates reusable character identities, design specifications, and continuity-safe variants.
---

# Character Design

## Purpose
Create canonical character profiles reusable across scenes.

## Inputs
Story, style pack, character descriptions, references, and technical constraints.

## Procedure
1. Assign a stable character ID.
2. Define silhouette, proportions, face, palette, materials, and distinctive features.
3. Define approved outfit, expression, and pose variants.
4. Choose a rig or procedural construction based on verified tools.
5. Save machine-readable properties in characters/<id>/character.json.
6. Save human-readable constraints in characters/<id>/identity.md.
7. Create visual references when supported.
8. Record revisions without silently replacing approved identity.

## Outputs
Character profile, identity specification, asset references, and variant definitions.

## Acceptance checks
- [ ] Stable ID and canonical appearance documented.
- [ ] Variants are explicit.
- [ ] Profile is usable by the selected scene pipeline.
- [ ] Continuity constraints are testable.
