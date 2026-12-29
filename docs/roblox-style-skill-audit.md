# Audit: Supplied Roblox Animation Skill

## Verdict

**Useful as a production-method reference, not as a drop-in Roblox tool or engine.**

The supplied archive contains a skill named `blocky-3d-story-video`. Despite the Roblox-style label, its own README describes a code-rendered blocky-avatar video workflow. The nested skill package uses a custom **Three.js + Remotion** renderer. It does not appear to be a Roblox Studio plugin or a Roblox runtime integration.

The package is therefore conceptually compatible with this repository's code-first animation direction, but its custom engine and data formats are not directly interchangeable with our Sculta → Three.js → Shot Director → GSAP → Remotion pipeline.

## What the supplied package actually contains

- A nine-stage production process: titles, script, voice-over, characters, beats/storyboard, project file, render, quality review and learning.
- Explicit user approval gates between major production stages.
- A custom Three.js rendering engine hosted inside a Remotion composition.
- Data-driven cast and story files.
- Character sheets and face sheets.
- Blocky, toy-like avatars with simple drawn faces.
- Word-timed facial expressions and gestures.
- World-space walking paths and tracking-camera behavior.
- Procedural crowds, sets, lighting looks, visual effects and camera recipes.
- Narration alignment, sound-effect placement, audio mixing and quality-scoring scripts.
- A lessons file that carries concrete improvements into later videos.

The supplied engine's `Engine.ts` imports Three.js and renders frames from an explicit frame number. Its Remotion canvas host calls that engine from the composition frame. This is a useful deterministic-rendering pattern.

## What we should reuse

| Technique | Why it helps this project | Adaptation |
|---|---|---|
| Approval gates | Prevents expensive work being redone | Keep gates for story, character, storyboard, first preview and final render |
| Character and face sheets | Catches identity problems early | Generate sheets from our actual Three.js/2D-rig assets |
| Word/beat-timed gestures | Makes narration feel connected to acting | Drive actions from GSAP timeline labels or frame-based event data |
| Live expressions and blinking | Prevents static faces | Add optional expression, blink and talk controls to character rigs |
| Real travel paths | Stops walk cycles from looking like treadmill motion | Move the actor in world space and coordinate the camera |
| Camera-aware staging | Improves dialogue readability | Use Shot Director plans and check screen direction |
| Early/late shot previews | Reveals motion problems a poster frame hides | Inspect representative frames near both ends of moving shots |
| Audio plan and QA | Makes sound part of the edit rather than an afterthought | Keep narration, music and SFX cues in the shot data |
| Measured QA and lessons | Makes iteration evidence-based | Record actual render checks and concrete lessons per project |

## What we should not copy directly

- The original package has its own engine, scene catalogue, character schema, shot schema, unit conventions, camera recipes and command scripts. These are not drop-in modules.
- Its example avatar scale, coordinate axes, camera values, expression IDs, gesture IDs and set names must not be assumed to match our scenes.
- Its renderer and Remotion host are useful references, but we should not replace our current Three.js integration without a measured comparison and user approval.
- Do not use Roblox Studio, Roblox plugins or Roblox-only APIs for this project.
- Do not copy sample stories, characters or reference-channel designs. Create original content.
- The archive includes sound assets with different provenance. Do not redistribute or reuse them until the specific asset's license and attribution are verified.

## Fit with the current character direction

The user has also chosen **2D stickmen inside a 3D world** as a recurring visual style. Keep that as the default when the brief asks for it. The blocky-avatar approach is an optional style pack, not a reason to replace stickmen automatically.

For stickmen:
- Keep the character as a separate SVG/Canvas2D rig.
- Anchor it to a world-space point in Three.js.
- Use a contact shadow or shadow proxy so it sits in the environment.
- Animate limbs, face and body from deterministic frame time.
- Let Three.js own the world and camera.

For blocky toy avatars:
- Use simple geometric body parts and a consistent palette.
- Keep the face as a separately controlled layer where practical.
- Use character sheets to lock proportions, outfit and color identity.
- Verify whether the required character rig can be built with Sculta plus Three.js; Sculta itself is not a skeletal animation system.

## Repository integration

The transferable workflow has been adapted into:

`.agents/skills/blocky-story-animation/SKILL.md`

Use that local adapter when a project benefits from blocky characters, expressive face changes, word-timed acting, crowds, narration-led shorts or a more formal approval/QA loop. It deliberately defines a project-owned data contract rather than pretending the supplied package's JSON schema is compatible.

**Recommendation:** keep this as an optional specialist skill beside the main workflow. Borrow its production discipline and animation ideas, but keep our existing Sculta/Three.js/Shot Director/GSAP/Remotion architecture as the source of truth.
