# Character Production System

This system gives every recurring character one canonical identity record and a validated registry entry. It is designed for the repository's primary visual style: 2D characters staged inside a Three.js 3D world. It also supports 3D mesh and 2D overlay characters.

## Project layout

```text
characters/
  _template/
    character.json
  <character-id>/
    character.json
    source/
    exports/
    references/
production/
  character-registry.json
```

The generator seeds `characters/_template/character.json`. Copy that folder to a new lowercase kebab-case character ID, then replace every template value. Add the character to the registry:

```json
{
  "characters": [
    {
      "id": "stickman-scout",
      "name": "Stickman Scout",
      "definition": "characters/stickman-scout/character.json"
    }
  ]
}
```

The definition path and all non-null asset paths must remain inside the project directory. Paths are project-relative.

## Canonical character definition

The template defines:

- Stable ID, display name, story role and representation medium.
- Visual identity: silhouette, proportions, palette, materials, face, wardrobe, props and distinctive features.
- Rig contract: rig type, coordinate space, root control, controls, supported capabilities and known unsupported features.
- Continuity: canonical scale, ground contact, screen orientation, identity invariants and permitted variations.
- Expressions and actions with stable IDs and descriptions.
- Source, export and reference paths.

Expressions and actions describe the intended performance vocabulary. They do not magically implement a rig or create animation code. The animation department must verify each named control exists before using it.

## Continuity rules

1. Treat silhouette, proportions, palette, face style and distinctive features as identity invariants.
2. Expression, pose and temporary prop state may change without redesigning the character.
3. Keep canonical scale and ground contact consistent across scenes.
4. Record intentional wardrobe, prop or design changes as approved variants.
5. Never silently replace the approved source asset. Preserve revisions and record which version each shot uses.
6. For 2D-vector-in-3D characters, keep the character's local rig separate from the Three.js world transform. The world transform handles placement and orientation; local controls handle acting.
7. Keep a consistent line-weight and camera-facing policy. If the character must always face camera, document the billboarding or orientation behavior in the implementation rather than assuming it.

## Suggested action vocabulary

Start with idle, walk, run, turn, point and react. Add sit, jump, look-at, wave, talk, laugh, stumble or interact only when the story needs them and the rig supports them. Each action should specify its controls, loop behavior, root-motion behavior and timing in the project's animation cues.

## Validation

From the repository root:

```bash
python tools/validate_characters.py projects/<project-id>
```

The validator checks registry structure, unique IDs, character definition fields, expression/action IDs, rig controls, positive canonical scale and project-contained asset paths. It uses Python's standard library only.

A passing validation means the metadata is structurally consistent. It does **not** prove that a character asset exists visually, that a rig works, or that Three.js can load it. Those require runtime import and preview tests.

## Rig source routes

- **Static geometry via Sculta**: use for static character shapes, props and environments. Record `provenance.origin: "sculta-generated"`, keep the editable `source_file`, and keep rigged/skinned/animated capabilities false. Sculta does not provide skeletal rigs or animation.
- **External rigged import**: for a rigged, skinned or animated character, use the generic route in [Asset integration](asset-integration.md) and `templates/asset-manifest.rigged-character.example.json`. Record real creator, license, rigging/animation tool and exact clip names. The Khronos Fox test in [character-integration-test.md](character-integration-test.md) is one reference fixture, not the only allowed source.
- **Procedural or 2D-vector rigs**: implement and verify the actual rig in the project; record its capabilities honestly in the character definition and asset manifest.

## Production handoff

Creative approves the canonical design and continuity invariants. Asset production creates source/export files and records their actual formats, provenance and rig capabilities in `production/asset-manifest.json`. Animation verifies rig controls and creates deterministic, seekable timelines. QA checks identity, scale, ground contact and visible continuity across representative shots.
