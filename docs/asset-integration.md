# Sculta → Three.js Asset Integration

This contract makes the Sculta-to-Three.js handoff explicit and testable. The primary interchange format is binary glTF (.glb): Sculta documents GLB export, and Three.js provides GLTFLoader.

## Handoff

1. Create and inspect the asset with the installed Sculta skill/runtime.
2. Export a self-contained GLB. Bundle materials and textures where supported.
3. Store source and export under assets/<asset-id>/.
4. Register the asset in production/asset-manifest.json.
5. Run python tools/validate_assets.py projects/<project-id>.
6. Load the GLB with the project's pinned Three.js GLTFLoader.
7. Inspect scale, orientation, pivot, hierarchy, materials, textures, shadows and bounding box.
8. Record tested Three.js version and test-scene path. Only then set status to import-tested; use approved only after the asset approval gate.

## Rigged character boundary

A valid GLB can contain a static mesh, a skinned mesh, animation clips, or a combination. Do not infer skeletal support merely because a file has a `.glb` extension or loads successfully.

The bundled Sculta skill describes Sculta as a static geometry/CAD tool and explicitly states that it does not provide skeletal animation, skinning, 2D vector rigs or blend shapes. Use Sculta for static character-shaped geometry, props and environments only unless a future verified Sculta release documents and passes a rigging test.

For an animatable character:
1. Obtain a rigged/skinned GLB from a separately verified rigging/animation workflow.
2. Preserve its editable source, export settings, license and provenance.
3. Confirm the GLB contains a skin, joint hierarchy and intended animation clips.
4. Load it with the pinned Three.js `GLTFLoader`; verify a `SkinnedMesh` and inspect the actual skeleton.
5. Clone skinned scenes with `SkeletonUtils.clone()` when they need independent instances.
6. Play or seek clips through a deterministic frame-based `AnimationMixer` (for Remotion, set absolute time from `frame / fps`).
7. Inspect representative poses, deformation, foot contact, scale, orientation and continuity before approving the character.

The repository's automated reference test is documented in [character-integration-test.md](character-integration-test.md). It uses the Khronos Fox sample to prove the GLB skin + animation + Three.js + Remotion render path. It does not prove Sculta generated or rigged that character, and it does not certify arbitrary production assets.

## Why GLB

GLB is a single-file glTF 2.0 container and is the most direct documented route from Sculta into the Three.js glTF loader. OBJ may be useful for exceptional compatibility cases, but material sidecars and axis/unit conventions make it a less reliable default. STEP, STL and other CAD formats are not part of this runtime contract.

Do not assume an export is compatible because Sculta can write its extension. Verify actual GLB output from the installed runtime and load it in the target project.

## Manifest

Use templates/asset-manifest.example.json as the reference. Each asset record declares a stable ID, role, source tool, project-relative source/export paths, format, lifecycle status, source/export axes, normalized units, placement, rotation, scale, expected mesh/material counts, optional SHA-256 and byte-size integrity values, and runtime test evidence.

Allowed statuses: source-only, exported, import-tested, approved, blocked. Do not mark import-tested without a real loader test. The validator rejects runtime-verified statuses without evidence.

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

Production code should report nested mesh/material counts, loading errors and missing resources, and dispose resources when unloading an asset.

## Validation

Run:

~~~bash
python tools/validate_assets.py projects/<project-id>
~~~

The standard-library validator checks manifest fields, unique IDs, project-contained paths, GLB v2 header/chunks, embedded JSON, bundled buffer/image dependencies, expected mesh/material counts and optional hashes. It does not run WebGL, prove visual quality, or confirm that a Three.js runtime can render the asset.

A passing structural check is only the export gate. The import-tested gate requires actual GLTFLoader.loadAsync() in the target Three.js application and visual inspection of a representative frame.

## Failure handling

- Missing or malformed GLB: re-export from the original Sculta source; do not hand-edit binary headers.
- External texture/buffer URI: re-export as self-contained GLB or explicitly extend the contract with verified dependency files.
- Wrong orientation: inspect the GLB and apply a documented conversion at export or in an asset-specific adapter; never globally rotate every asset.
- Wrong scale: compare measured bounds with canonical dimensions, then correct source units or a recorded per-asset scale.
- Missing materials/textures: inspect source material setup and exporter support; record intentional fallback.
- Loader failure: record exact Three.js version, error, path and compression extensions; do not mark import-tested.

## Acceptance gate

- [ ] Source and export exist inside the project.
- [ ] GLB v2 structure and bundled dependencies validate.
- [ ] Scale, up axis, forward axis and pivot are documented.
- [ ] Expected mesh/material structure is present.
- [ ] Pinned Three.js GLTFLoader loads it successfully.
- [ ] Preview confirms orientation, materials, lighting, shadows and ground contact.
- [ ] Manifest records runtime version, test scene and approval.
