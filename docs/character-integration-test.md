# Rigged character integration test

## What this test proves

The runtime smoke workflow downloads a real, externally authored, rigged glTF character fixture and exercises this path:

1. A pinned GLB asset is downloaded and its Git blob identity is checked.
2. Three.js `GLTFLoader` loads the GLB in the Remotion scene.
3. The test asserts that the asset contains a `SkinnedMesh` and an animation named `Walk`.
4. Three.js `AnimationMixer` plays that skeletal animation.
5. The mixer is seeked from the absolute Remotion frame (`frame / fps`), rather than advanced by accumulated deltas.
6. Remotion renders a 4-second MP4.
7. CI checks MP4 metadata and confirms that selected rendered frames differ, then uploads the MP4 and a contact sheet for visual review.

This is stronger than checking that a static model loads: it exercises a skinned mesh, a real animation clip, deterministic frame seeking, and the actual Remotion render path.

## Test fixture and attribution

The fixture is the **Fox** sample from KhronosGroup's glTF Sample Assets:

- Model page: https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox
- Immutable source commit: `5bad5aaa0bbb5d0f9cdc934e626f27d0df1e79b8`
- Git blob SHA-1: `1ef5c0d05658caea339680fe581aa2c8302b3365`
- Downloaded file: `Models/Fox/glTF-Binary/Fox.glb`
- Animation clips documented by the asset: Survey, Walk, Run.
- Attribution: © 2014 PixelMannen (model, CC0 1.0); © 2014 tomkranis (rigging and animation, CC BY 4.0); © 2017 AsoboStudio and scurest (glTF conversion, CC BY 4.0).

See the model's own README and the linked licenses for the complete notices. The fixture is downloaded during CI rather than copied into this repository. The immutable commit and Git blob check make the test input identifiable and reproducible.

## What this test does not prove

- It does **not** prove Sculta can rig, skin, or animate a character. The repository's Sculta skill documents static geometry output and explicitly excludes skeletal animation and skinning.
- It does not prove every Sculta export, arbitrary GLB, bone naming scheme, or animation clip is compatible.
- It does not prove a custom character's identity, deformation quality, foot contact, acting, or cinematic quality.
- It does not validate the user's own character assets. Each production character still needs its own import, rig mapping, preview, and visual QA.

For a production character, use the generic rigged-character import route in [asset-integration.md](asset-integration.md): use a verified rigged GLB from a tool that actually supports rigging/animation, preserve its provenance and source files, declare the required manifest `provenance` and `capabilities` fields, and create a per-character mapping adapter where needed. The Fox fixture below is one pinned reference test of that route, not the only allowed character source. Sculta can still contribute static props or geometry in the same scene.

## Run locally

From a generated project root, install the pinned dependencies, download the fixture from the immutable URL shown in the runtime workflow, then run:

```bash
npx tsc --noEmit
npx remotion render src/remotion/rigged-character-index.tsx RiggedCharacterIntegrationTest renders/preview/rigged-character-integration.mp4 --codec=h264 --concurrency=1
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of json renders/preview/rigged-character-integration.mp4
```

The complete reproducible download, integrity, render, metadata, and frame-difference checks are maintained in `.github/workflows/runtime-render.yml`.

## Evidence interpretation

A green CI run proves that this particular pinned rigged GLB loaded, its expected skin and Walk clip were found, and the Remotion render produced a technically valid MP4 whose sampled frames differ. It does not replace human visual inspection. Review the uploaded contact sheet and MP4 before claiming visual quality.
