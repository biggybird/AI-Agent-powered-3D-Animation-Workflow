# Project generator

Create a fresh, isolated production workspace from the repository's canonical project and task-graph templates.

From the repository root:

```bash
python tools/create_project.py --name robot-space-garden --title "Robot in the Space Garden" --description "A tiny robot discovers a glowing garden on a distant moon." --style stickman-3d-world --duration 45
```

Optional video settings:

```bash
python tools/create_project.py --name sample-short --title "Sample Short" --style 3d-cartoon --duration 30 --fps 30 --width 1920 --height 1080
```

Supported styles: `3d-cartoon`, `anime-inspired`, `stickman-3d-world`, `low-poly`, `realistic`.

The generator creates a folder under `projects/<name>/` by default. Use `--projects-dir PATH` to choose another parent directory. It refuses to overwrite an existing project. `--force` only permits reuse of an existing empty directory.

## Generated workspace

- `project.config.json`: project, style, video and pipeline configuration.
- `production/brief.md`, `assumptions.md`, `tool-inventory.md`: production planning.
- `production/story.md`, `script.md`, `shot-list.md`: creative documents.
- `production/state.json`: seven-stage task graph for the orchestrator.
- `production/asset-manifest.json`, `character-registry.json`: structured registries. The asset manifest is seeded from the canonical GLB handoff schema.
- `production/storyboard/`, `production/qa/`: storyboard and QA spaces.
- `characters/_template/character.json`: canonical starter definition for each recurring character.
- `characters/`, `assets/`, `src/`, `renders/`: asset, source and output folders.
- `src/remotion/`: deterministic Three.js/Remotion starter composition, composition registration and local render config.
- `public/assets/`: runtime copies of approved assets served by Remotion. Canonical source exports remain under `assets/`.

Copy `characters/_template/` to `characters/<character-id>/`, edit the definition, and register it in `production/character-registry.json`. Validate the registry with `python tools/validate_characters.py projects/<project-id>`. See [Character production system](character-system.md).

The generator creates scaffolding only. It does not generate 3D assets, claim tools are installed, install dependencies, invoke external tools, or produce renders. Follow root `instructions.md` for the actual production workflow.

See [Sculta to Three.js Asset Integration](asset-integration.md) for asset storage, manifest fields and validation.

See [Deterministic Three.js to Remotion render bridge](render-bridge.md) for runtime dependencies, frame rules and render acceptance checks. The generator copies source scaffolding only; it does not install Remotion or execute a render.

## Animation starter

The generator copies templates/animation-library/ into src/animation/. It includes deterministic stick-figure motion clips and camera moves. See [Animation library documentation](animation-library.md). It does not create character assets or prove the motions work in the target runtime.

## Reproducible demonstration

Run `python tools/create_demo.py --projects-dir projects` to generate the Glowing Orb demo workspace with a filled shot list and a dedicated 10-second Remotion composition. See [the demo guide](../examples/glowing-orb-demo/README.md). The demo is a source-level integration example; it does not install dependencies or create an MP4.
