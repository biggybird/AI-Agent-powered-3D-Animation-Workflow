# Architecture

The workflow has three reusable layers.

## Core
The root instructions.md defines lifecycle, autonomy, tool discovery, continuity, verification, and delivery. It is the source of truth and should stay tool-independent.

## Skills
Focused procedures live under .agents/skills/. Each skill documents when to use it, inputs, procedure, outputs, and acceptance checks.

## Style packs
Visual guidance lives under styles/. A pack defines character design, materials, animation principles, camera language, lighting, and rendering priorities. It does not own orchestration or tool installation.

## Adapters
Agent-specific setup notes live under adapters/. Add an adapter only after testing it.

## Durable state
Do not rely only on chat history. Store stage, task graph, approvals, assumptions, blockers, and next actions in the project directory. Suggested file: production/state.json.

## Parallel execution
Each task has a stable ID, owner, inputs, outputs, dependencies, status, and acceptance criteria. Parallelize only tasks whose inputs are ready and output paths do not overlap. Integrate through a coordinator.
