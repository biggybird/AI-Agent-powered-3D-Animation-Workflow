# Project generator

Create a fresh, isolated production workspace from the repository's canonical project and task-graph templates.

From the repository root:

```bash
python tools/create_project.py --name robot-space-garden --title "Robot in the Space Garden" --description "A tiny robot discovers a glowing garden on a distant moon." --style stickman-3d-world --duration 45
```

Optional video settings and output selection:

```bash
python tools/create_project.py --name sample-short --title "Sample Short" --style 3d-cartoon --duration 30 --fps 30 --formats 16:9,9:16
python tools/create_project.py --name square-campaign --title "Square Campaign" --fps 60 --formats 1:1
python tools/create_project.py --name custom-short --title "Custom Short" --duration 45 --fps 60 --formats 9:16
```

Supported styles: `3d-cartoon`, `anime-inspired`, `stickman-3d-world`, `low-poly`, `realistic`.

Supported output formats: `16:9` (1920×1080), `9:16` (1080×1920), and `1:1` (1080×1080). By default, generated projects are configured for both landscape and portrait. The selected formats are saved to `video.output_formats` in `project.config.json`. The first selected format defines the primary `video.width`, `video.height`, and `video.aspect_ratio` metadata. Custom pixel dimensions are not supported by this preset renderer, so the generator does not expose `--width` or `--height`.

After installing the approved runtime dependencies, run `npm run render:all` inside the generated project. It renders every configured format from the same scene. To override the configuration for one run, use `npm run render:all -- 16:9,9:16,1:1`. Use `--fps=60` for 60 FPS, or `--fps=30,60` to render both frame rates. The project generator accepts `--fps 30` or `--fps 60`; 30 is the default. Generated Remotion compositions use the requested `--duration` and `--fps` values. The render script defaults to the configured FPS, while `--fps=30,60` can override it to render both variants. Outputs are saved separately under `renders/final/`.

The generator creates a folder under `projects/<name>/` by default. Use `--projects-dir PATH` to choose another parent directory. It refuses to overwrite an existing project. `--force` only permits reuse of an existing empty directory.

## Generated workspace

- `project.config.json`: project, style, video and pipeline configuration, including output formats. Its `output` paths match the generated `renders/preview` and `renders/final` folders; `video.output_formats`/`video.fps` drive the post-production outputs in `state.json`; and `workflow.approval_checkpoints` drive which tasks require approval. `templates/project.config.example.json` is the canonical config template.
- `production/brief.md`, `assumptions.md`, `tool-inventory.md`: production planning.
- `production/story.md`, `script.md`, `shot-list.md`: creative documents.
- `production/state.json`: seven-stage task graph for the orchestrator using schema version 2, including approval state and evidence fields. Post-production outputs use the generated format/FPS filenames (for example `renders/final/final-9x16.mp4` or `final-16x9-60fps.mp4`), and QA lists the visual report. See [Production orchestrator contract](production-orchestrator.md) and [Stage handoff contracts](stage-contracts.md).
- `production/asset-manifest.json`, `character-registry.json`: structured registries.
- `production/storyboard/`, `production/qa/`: storyboard and QA spaces; `production/qa/visual-report.json` is seeded unreviewed with schema version 2.
- `characters/_template/character.json`: canonical starter definition for each recurring character.
- `characters/`, `assets/`, `src/`, `renders/`: asset, source and output folders.
- `src/remotion/`: deterministic Three.js/Remotion starter with landscape, portrait and square compositions.
- `tools/render_all.mjs`: sequential multi-format MP4 renderer.
- `public/assets/`: runtime copies of approved assets served by Remotion. Canonical source exports remain under `assets/`.

Copy `characters/_template/` to `characters/<character-id>/`, edit the definition, and register it in `production/character-registry.json`. Validate the registry with `python tools/validate_characters.py projects/<project-id>`. See [Character production system](character-system.md).

The generator creates scaffolding only. It does not generate 3D assets, claim tools are installed, install dependencies, invoke external tools, or produce renders. Follow root `instructions.md` for the actual production workflow.

See [Sculta to Three.js Asset Integration](asset-integration.md) for asset storage, manifest fields and validation, and [Deterministic Three.js to Remotion render bridge](render-bridge.md) for runtime dependencies, frame rules and render acceptance checks.

## Animation starter

The generator copies `templates/animation-library/` into `src/animation/`. It includes deterministic stick-figure motion clips and camera moves. See [Animation library documentation](animation-library.md). It does not create character assets or prove the motions work in the target runtime.

## Reproducible demonstration

Run `python tools/create_demo.py --projects-dir projects` to generate the Glowing Orb demo workspace with a filled shot list and a dedicated 10-second Remotion composition. The demo now registers landscape, portrait and square compositions and can be rendered through `npm run render:all`. See [the demo guide](../examples/glowing-orb-demo/README.md).


## Known limitations and expectations

- The starter's automatic portrait/square adjustment only scales horizontal subject spacing. It does not intelligently redesign every shot, camera move, or composition for each aspect ratio. Review every requested format and add shot-specific camera/blocking overrides where needed.
- Generated starter compositions now use the requested duration: `duration_seconds × fps` frames for each selected aspect-ratio/FPS composition. This changes composition length, not story content. Agents must still author or retime scene beats to fill the requested duration; the starter scene remains a simple fixed sequence and does not automatically invent additional story action.
- 60 FPS doubles the number of frames compared with 30 FPS for the same duration. It can increase render time, storage, and compute use; it does not make a video twice as long.
- Frame-rate variants use the same frame-driven scene logic. They do not automatically create more detailed character animation or guarantee that every external asset/animation system samples correctly at 60 FPS. Verify motion and timing at both rates.
- The project generator creates scaffolding only. It does not generate characters, install external tools, or guarantee that Sculta exports are compatible with the runtime.
- Static validators check structure/contracts, not visual quality. Inspect rendered frames and full videos before claiming visual approval.
