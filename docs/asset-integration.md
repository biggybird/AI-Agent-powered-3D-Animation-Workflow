# Asset Integration: Sculta and External Rigged Characters

This contract makes the asset handoff into Three.js explicit and testable. The primary interchange format is binary glTF (.glb): Sculta documents GLB export for static geometry, and Three.js provides GLTFLoader. Rigged characters follow a separate, verified import route documented below.

## Sculta scope decision rule

| Production need | Required route |
| --- | --- |
| Static props, environments, mechanical parts, static character-shaped geometry | Generate with Sculta, export a self-contained GLB, and record `provenance.origin: "sculta-generated"`. |
| Rigged, skinned or animated character | Do not use or claim Sculta rigging. Follow the generic external rigged-character import route and record `provenance.origin: "external-import"`. |
| Sculta is missing or cannot export a compatible GLB | Stop, report the blocker and propose a tested alternative for approval. Never silently substitute another tool or fabricate a successful handoff. |
| Procedural Three.js geometry with no external file | Record the asset or character accordingly and do not mislabel it as a Sculta GLB export. |

The bundled Sculta skill describes Sculta as a static geometry/CAD tool and explicitly excludes skeletal animation, skinning, 2D vector rigs and blend shapes. Static character shapes are allowed; a rig is not. The asset validator enforces this boundary: Sculta-generated entries must keep `rigged`, `skinned` and `animated` false and must include an existing `source_file`.

## Sculta static asset handoff

1. Create and inspect the asset with the installed Sculta skill/runtime.
2. Export a self-contained GLB. Bundle materials and textures where supported.
3. Preserve the editable Sculta source and store source and export under `assets/<asset-id>/`.
4. Register the asset in `production/asset-manifest.json` with `provenance`, `capabilities`, source/export paths, axes, units and expected structure.
5. Run `python tools/validate_assets.py projects/<project-id>`.
6. Load the GLB with the project's pinned Three.js GLTFLoader.
7. Inspect scale, orientation, pivot, hierarchy, materials, textures, shadows and bounding box.
8. Record the tested Three.js version, test scene and verification booleans. Only then set status to `import-tested`; use `approved` only after the asset approval gate.

## Generic rigged-character import route

The Khronos Fox test in [character-integration-test.md](character-integration-test.md) is one pinned reference fixture. It is not the only allowed source. Any character produced by a permitted, separately verified rigging/animation workflow can use this route:

1. Create or obtain the rigged/skinned GLB from a workflow other than Sculta (Blender remains forbidden). Record the tool, revision, author credits, license or permission, and source URL in `provenance`.
2. Preserve an editable rig source when the license and tool permit it under `characters/<character-id>/source/` or `assets/<asset-id>/source/`, and put the runtime export under the matching `exports/` folder.
3. Confirm the GLB contains the expected skeleton/skin and animation clips. `tools/validate_assets.py` reports GLB skin count and animation clip names and rejects mismatches with the manifest.
4. Register the asset in `production/asset-manifest.json` using `templates/asset-manifest.rigged-character.example.json` as the reference. Set `provenance.origin` to `external-import` (or `hand-authored`/`procedural` for a genuinely project-authored rig), and declare `capabilities.rigged`, `skinned`, `animated` and the exact `animation_clips` names.
5. Link the character definition (`characters/<character-id>/character.json`) and asset manifest entry by stable IDs; the character registry records the rig contract and controls, while the manifest records the file provenance and GLB capabilities.
6. Load it with the pinned Three.js `GLTFLoader`; verify a `SkinnedMesh`, inspect the actual skeleton and controls, and play or seek each listed clip with a deterministic frame-based `AnimationMixer` (for Remotion, use absolute time from `frame / fps`).
7. Clone skinned scenes with `SkeletonUtils.clone()` when they need independent instances.
8. Inspect representative poses, deformation, foot contact, scale, orientation and continuity. Record `runtime_test.rig_verified`, `skinned_mesh_verified` and `animations_verified` only after the actual runtime test.
9. Run `python tools/validate_assets.py projects/<project-id>`. Setting `import-tested` or `approved` requires the relevant verification booleans plus Three.js version and test scene.

Minimal manifest fields for an imported rigged character:

```json
{
  "source_tool": "External rigging workflow",
  "provenance": {
    "origin": "external-import",
    "creator": "Model/rig/animation credits",
    "license": "Exact license or permission",
    "source_url": "https://source.example/asset",
    "notes": "Rigging tool, revision and attribution"
  },
  "capabilities": {
    "rigged": true,
    "skinned": true,
    "animated": true,
    "animation_clips": ["Idle", "Walk"]
  }
}
```

The validator intentionally does not certify rig quality, acting or arbitrary GLB compatibility. Those remain runtime and visual QA checks.

## Why GLB

GLB is a single-file glTF 2.0 container and is the most direct documented route from Sculta and rigging tools into the Three.js glTF loader. OBJ may be useful for exceptional compatibility cases, but material sidecars and axis/unit conventions make it a less reliable default. STEP, STL and other CAD formats are not part of this runtime contract.

Do not assume an export is compatible because a tool can write its extension. Verify actual GLB output from the installed runtime and load it in the target project.

## Manifest (schema version 2)

Use `templates/asset-manifest.example.json` for a static Sculta asset and `templates/asset-manifest.rigged-character.example.json` for a rigged import. Each asset record declares:

- stable ID, display name, role and source tool;
- `provenance`: `origin` (`sculta-generated`, `external-import`, `procedural`, `hand-authored`), `creator`, `license`, optional `source_url` and `notes`;
- `capabilities`: `rigged`, `skinned`, `animated` booleans and `animation_clips` names;
- project-relative source/export paths, format and lifecycle status;
- source/export axes, normalized units, placement, rotation and scale;
- expected mesh/material counts, optional SHA-256 and byte-size integrity values;
- runtime test evidence, including `rig_verified`, `skinned_mesh_verified` and `animations_verified` booleans when relevant.

Allowed statuses: `source-only`, `exported`, `import-tested`, `approved`, `blocked`. Do not mark `import-tested` without a real loader test. The validator rejects runtime-verified statuses without evidence.

## Coordinate systems and scale

Sculta's documented modeling coordinates are Z-up with default meters. glTF uses Y-up and meters. The export step must produce a glTF-conformant file; record source and export axes explicitly and inspect loaded orientation. Do not add a guessed 90-degree rotation to every asset. If the exporter does not perform conversion, implement a documented per-asset adapter and verify it visually.

Keep model-local transforms separate from scene placement. Preserve a useful origin/pivot and place the loaded root group in the scene. Check bounding-box dimensions against intended scale and confirm ground contact.

## Three.js loader example

~~~js
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const loader = new GLTFLoader();
const gltf = await loader.loadAsync("/assets/hero-prop/exports/model.glb");
const assetRoot = gltf.scene;
assetRoot.name = "hero-prop";
scene.add(assetRoot);

const bounds = new THREE.Box3().setFromObject(assetRoot);
const size = bounds.getSize(new THREE.Vector3());
const center = bounds.getCenter(new THREE.Vector3());
console.info({ name: assetRoot.name, size: size.toArray(), center: center.toArray(),
  animations: gltf.animations.map((clip) => clip.name) });
~~~

Production code should report nested mesh/material counts, skin/skeleton presence, loading errors and missing resources, and dispose resources when unloading an asset.

## Validation

Run:

~~~bash
python tools/validate_assets.py projects/<project-id>
~~~

The standard-library validator checks manifest schema version 2, required provenance and capability fields, unique IDs, project-contained paths, GLB v2 header/chunks, embedded JSON, bundled buffer/image dependencies, expected mesh/material counts, GLB skin and animation clips, Sculta static-only claims, optional hashes and runtime verification flags. It does not run WebGL, prove visual quality, or confirm that a Three.js runtime can render the asset.

A passing structural check is only the export gate. The `import-tested` gate requires actual `GLTFLoader.loadAsync()` in the target Three.js application and visual inspection of a representative frame.

## Failure handling

- Missing or malformed GLB: re-export from the original source; do not hand-edit binary headers.
- External texture/buffer URI: re-export as self-contained GLB or explicitly extend the contract with verified dependency files.
- Wrong orientation: inspect the GLB and apply a documented conversion at export or in an asset-specific adapter; never globally rotate every asset.
- Wrong scale: compare measured bounds with canonical dimensions, then correct source units or a recorded per-asset scale.
- Missing materials/textures: inspect source material setup and exporter support; record intentional fallback.
- Loader failure: record exact Three.js version, error, path and compression extensions; do not mark `import-tested`.
- Sculta rigging claim: change the asset route to the external rigged-character route with real provenance or remove the rig claim; never relabel a static export as rigged.

## Acceptance gate

- [ ] Source and export exist inside the project (Sculta entries require editable source).
- [ ] GLB v2 structure and bundled dependencies validate.
- [ ] Provenance (origin, creator, license) and capabilities (rigged/skinned/animated/clips) are recorded and match the GLB.
- [ ] Scale, up axis, forward axis and pivot are documented.
- [ ] Expected mesh/material structure is present.
- [ ] Pinned Three.js GLTFLoader loads it successfully.
- [ ] Rig/skin/animation runtime checks are recorded for rigged characters.
- [ ] Preview confirms orientation, materials, lighting, shadows and ground contact.
- [ ] Manifest records runtime version, test scene and approval.
