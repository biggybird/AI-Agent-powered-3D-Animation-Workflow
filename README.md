# AI-Agent-powered-3D-Animation-Workflow

An open, modular workflow for compatible AI agents to plan, create, inspect, and package 3D animated videos using tools available in the user's environment.

**One workflow. Any compatible agent. Flexible tools. Reproducible projects.**

This repository is a collection of workflow instructions, reusable skills, visual-style packs, templates, and examples. It is not a standalone animation application and does not bundle an AI model or renderer.

## What it does

- Turns a natural-language idea into a brief, script, storyboard, and shot list.
- Inspects available tools before selecting a pipeline.
- Detects a visual style and allows manual override.
- Maintains reusable character identities and continuity.
- Builds scenes with camera, lighting, and animation direction.
- Parallelizes independent tasks while respecting dependencies and file ownership.
- Renders previews, inspects results, and performs quality checks.
- Packages final video, editable source, reusable assets, and production documentation.

## Design principles

1. Universal core in instructions.md.
2. Modular specialist skills under .agents/skills/.
3. Tool-aware, not tool-locked.
4. Hybrid autonomy with approval checkpoints.
5. Persistent character identity and reusable assets.
6. Reproducible project structure and honest verification.

## Repository layout

    instructions.md
    .agents/skills/
    styles/
    adapters/
    templates/
    examples/
    docs/

Read docs/architecture.md and docs/workflow.md for the system design.

## Quick start

1. Clone or download this repository.
2. Open it in an AI agent that can read project files.
3. Ask the agent to read instructions.md and inspect available skills and tools.
4. Give it an animation brief.
5. Let it generate project configuration and a production plan.
6. Review approval checkpoints, then let production proceed.

Example prompt:

> Create a 30-second 3D short about a tiny robot discovering a glowing garden. Use a stylized cartoon look, 16:9 framing, and 30 FPS. Inspect my available tools first. Work autonomously, but ask me to approve the character design and first preview. Deliver the editable project and final video.

## Agent compatibility

instructions.md is the universal source of truth. Skills use the SKILL.md convention under .agents/skills/. Agent products have different discovery rules. Do not assume that .agents/ automatically activates skills in every agent. If needed, explicitly point the agent to instructions.md and relevant SKILL.md files. See docs/agent-compatibility.md.

## Tool philosophy

Blender is not required. The workflow discovers tools at runtime. Three.js, Remotion, Sculta, FFmpeg, and other applications are possible choices, not guaranteed dependencies. See docs/tool-selection.md.

## Style packs

Initial packs cover 3D cartoon, anime-inspired 3D, stickman in a 3D world, low-poly, and realistic 3D. They provide broad original visual direction, not instructions to copy a living artist or existing franchise.

## Project output

Projects should include final video, editable source, reusable assets, configuration, storyboard, shot list, continuity notes, dependencies, and a quality report. See docs/project-structure.md and templates/project-template/.

## Status

Early workflow foundation. The core instructions, starter skills, style packs, and templates are being established. Tool integrations and end-to-end examples must be validated in the target environment.

## Contributing

See CONTRIBUTING.md. Keep skills focused, document inputs and outputs, avoid hard dependencies, and include verification steps.

## License

MIT. See LICENSE.
