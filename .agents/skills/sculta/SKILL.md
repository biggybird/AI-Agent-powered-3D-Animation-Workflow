---
name: sculta
description: Create, modify, inspect, convert, render, and export watertight 3D polyhedral models using the Sculta headless Rust modeling engine. Use for procedural props, environment pieces, character parts, and supported 3D asset exports.
---

# Sculta: Headless 3D Modeling

Sculta is a pure-Rust, headless solid-modeling engine. It is useful for procedural 3D assets and CAD-like geometry. It is not a character animation or rigging system.

## Interface

Prefer the Sculta MCP server when available:
```bash
sculta-mcp --root <project-dir>
```
Or use the CLI:
```bash
sculta spec
sculta spec --topic patterns
sculta lint --json <file>
sculta eval --strict --critique --profile visual --scene --out scene.glb --render preview.png --view quad --size 1024 < script.sculta
sculta convert <input> -o <output>
```
Confirm the installed version and exact CLI/MCP schema before running commands. Use the installed tool's own spec for syntax and supported formats.

## Workflow modes

### Exact specification
When dimensions or tolerances are given:
1. Define units explicitly.
2. Build parametrically using named dimensions and reusable macros.
3. Batch related geometry into as few evaluations as practical.
4. Verify watertightness, non-manifold count, dimensions and volume.
5. Render one diagnostic preview.

### Open-ended hero prop
Do not stop at primitive blockout merely because geometry is watertight.
1. Read the patterns reference.
2. Decompose the object into functional sub-parts.
3. Use distinct materials and named groups.
4. Add contour, bevel, revolve, loft, sweep, surface detail and repeated hardware where appropriate.
5. Render a multi-view preview.
6. Inspect silhouette, proportions, contacts, bevels and secondary details.
7. Make targeted edits and repeat for two or three refinement passes.

## Rules

- Sculta uses Z-up and defaults to meters. Set units deliberately.
- Use strict evaluation and inspect geometry before passing it downstream.
- For multi-part scenes, export with scene mode so all named parts and materials are preserved.
- Keep separate parts separate when they need independent materials or later animation.
- Preserve the source `.sculta` file, exported asset and preview.
- Never assume a GLB export contains a skeleton, skinning, blend shapes or animation clips.

## Animation workflow integration

Sculta can create solid props, environmental geometry and genuinely 3D character components. It does not provide a 2D vector rig, skeletal rigging, skinning or blend shapes.

For this repository:
- Use Sculta for props, set pieces, accessories and static character geometry.
- For 2D stickmen in a 3D world, build the character as a separate SVG/Canvas2D rig anchored in Three.js space, with a contact-shadow proxy.
- If a character must be fully 3D and articulated, verify a separate rigging/animation solution before promising that Sculta can provide it.
- Verify every exported asset by loading it in the target Three.js scene.

## Multi-part asset example

```sculta
units("mm")
body = box(40, 24, 12, z0=0)
  | bevel(vertical, 2, segs=3)
  | mat("paint", color=(0.18, 0.56, 0.60), metallic=0.2, roughness=0.45)
lens = cyl(7, 5, z0=12)
  | mat("glass", color=(0.35, 0.52, 0.72, 0.42), roughness=0.06, transmission=0.85)
```

Export and inspect the whole named scene. Adapt syntax to the installed Sculta spec; this example is illustrative, not a substitute for validation.
