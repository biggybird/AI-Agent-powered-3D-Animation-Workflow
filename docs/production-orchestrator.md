# Production Orchestrator Contract

The orchestrator is the control plane for one animation project. It tracks work; specialist skills perform domain work and the agent platform executes tools.

## Responsibilities

- Maintain a durable task graph in `production/state.json`.
- Assign each task to one of the six departments.
- Track dependencies, inputs, expected outputs, acceptance criteria and status.
- Identify tasks that are ready without starting work itself.
- Prevent a task from being marked complete while its dependencies are incomplete.
- Preserve failure and blocker information for recovery.
- Require evidence in task notes or QA artifacts before completion is reported.

## Task lifecycle

`pending → ready → in_progress → completed`

Alternative terminal or waiting states:

- `blocked`: cannot proceed until a named blocker is resolved.
- `failed`: execution was attempted and did not satisfy acceptance criteria.
- `skipped`: intentionally not required; explain why in notes.

A task is *ready* when it is pending and every dependency is completed or skipped. The CLI reports readiness; the agent decides when and how to execute the task.

## Task contract

Every task has:

- `id`: stable, unique identifier.
- `department`: one of Creative, Asset, Cinematography, Animation, Post-production, QA & Delivery.
- `title`: concise action.
- `status`: lifecycle value.
- `depends_on`: task IDs that must finish first.
- `inputs`: project-relative paths or named artifacts.
- `outputs`: expected project-relative paths.
- `acceptance_criteria`: observable conditions for completion.
- `notes`: execution evidence, blocker, failure reason or skip rationale.

Do not mark outputs as created unless they exist and have been inspected. A written plan is not evidence of a rendered result.

## Department handoffs

1. Creative hands off an approved brief, script, character bible, visual direction and storyboard.
2. Asset hands off source assets, tested exports and an asset manifest.
3. Cinematography hands off an approved shot list, camera plan and lighting plan.
4. Animation hands off scene/animation source and representative timestamp checks.
5. Post-production hands off preview, edit/audio/caption artifacts and final render.
6. QA & Delivery checks the actual artifacts and records passed, failed, not-run or not-applicable results.

Independent tasks may run in parallel only when their output paths do not overlap and their dependencies are satisfied.

## Recovery

On resume, read `production/state.json`, inspect the actual output paths for tasks marked completed, and reconcile the state before continuing. If an output is missing or invalid, reopen the task rather than trusting stale state.

## CLI

Run from the repository root:

```bash
python tools/production_orchestrator.py validate
python tools/production_orchestrator.py status
python tools/production_orchestrator.py ready
```

Use `--state path/to/state.json` to inspect another state file. The tool is deliberately a local, dependency-free task-graph manager. It does not invoke Sculta, Three.js, GSAP, Remotion, agent workers, package installers or renderers. Those actions must use verified interfaces in the actual runtime.
