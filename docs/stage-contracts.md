# Stage Handoff Contracts

Each production stage exchanges explicit files in the project workspace. The task graph in `production/state.json` records these paths; the orchestrator refuses to mark a task complete when a declared output or required approval is missing.

All paths are relative to the project root (the folder containing `project.config.json` and `production/`). Never use absolute paths or `..` segments.

## Approval checkpoints

`project.config.json` configures these checkpoints under `workflow.approval_checkpoints`. The generated task graph maps them to tasks:

| Config checkpoint | Task | Recorded with |
| --- | --- | --- |
| `story` | `creative-storyboard` | `approve creative-storyboard --by <name>` |
| `visual_identity` | `asset-build` | `approve asset-build --by <name>` |
| `preview` | `post-production` | `approve post-production --by <name>` |
| `final_delivery` | `qa-delivery` | `approve qa-delivery --by <name>` |

The project generator derives each mapped task's `approval.required` and `approval.status` from these checkpoints. For existing projects, if a checkpoint is disabled in the project configuration, update the task's `approval.required` to `false` and `approval.status` to `not_required` before validating the state.

## Stage contracts

### Creative — brief (`creative-brief`)

- Inputs: user brief and verified environment notes.
- Outputs: `production/brief.md`.
- Complete when the brief records premise, audience, tone, language, duration, style, format, constraints and assumptions.

### Creative — storyboard (`creative-storyboard`)

- Inputs: approved `production/brief.md`.
- Outputs: `production/script.md`, `production/storyboard/`.
- Complete when the script and storyboard cover the full planned duration.
- Requires the `story` approval before completion.

### Asset — characters, props, environments (`asset-build`)

- Inputs: `production/brief.md`, `production/storyboard/`, character/prop plans.
- Outputs: `production/asset-manifest.json`, `assets/`.
- Character source and exports live under `characters/<character-id>/` and are referenced by the manifest.
- Complete when every referenced asset has a verified export path, format, provenance and status.
- Requires the `visual_identity` approval before completion.

### Cinematography — shot plan (`cinematography`)

- Inputs: `production/storyboard/`, `production/asset-manifest.json`.
- Outputs: `production/shot-list.md`, `production/camera-plan.md`.
- Complete when every shot has purpose, framing, duration, camera behavior and continuity notes, and Shot Director output has been translated into Three.js camera behavior.

### Animation — source and cues (`animation`)

- Inputs: `production/asset-manifest.json`, `production/shot-list.md`, project configuration.
- Outputs: `src/animation/`, `production/animation-cues.json`.
- Complete when representative timestamps render deterministically without timing or continuity defects.

### Post-production — preview and final render (`post-production`)

- Inputs: `src/animation/`, `production/shot-list.md`, `production/asset-manifest.json`.
- Outputs: `renders/preview.mp4`, `renders/final.mp4`.
- Complete when the preview has been inspected and the configured formats render with the expected metadata.
- Requires the `preview` approval before completion.

### QA & Delivery — verification and packaging (`qa-delivery`)

- Inputs: final renders, repeat-render evidence and all upstream artifacts.
- Outputs: `production/qa/technical-report.md`, `production/qa/visual-report.json`, `production/completion-report.md`.
- Complete when all required `tools/qa_checks.py` checks passed, human frame/motion review and verdict are recorded, `tools/validate_visual_qa.py` exits 0, and the completion report separates completed, automated, manually reviewed, skipped and unavailable work.
- Requires the `final_delivery` approval before completion. The orchestrator runs the visual QA validator during completion and rejects any non-zero exit, even when the approval and output files exist.
- Repair attempts are bounded to 2 recorded attempts per check in `retry_log`; see [Visual QA](visual-qa.md).

## Evidence rules

`production_orchestrator.py complete <task-id>` records evidence for every declared output plus any `--evidence` paths:

- Files: path, size and SHA-256 digest, recorded at completion.
- Directories: path and file count at completion.

`verify` re-checks every completed task: evidence files must still exist with the same size and digest, directories must keep the same file count, declared outputs must exist and be non-empty, and required approvals must be approved. Changing an artifact after completion requires reopening the task, regenerating the outputs and re-completing it. For `qa-delivery`, the recorded evidence includes the checksummed `production/qa/visual-report.json`; changing it invalidates verification.

## Failure and skip rules

- A task cannot complete while dependencies are unfinished.
- A task cannot complete without its required approval.
- Declared outputs must exist and be non-empty; placeholders do not count.
- `blocked`, `failed` and `skipped` remain visible in state; document the reason in `notes`.
- A skipped task may satisfy a dependency only when the skip is intentional and documented.
- The orchestrator records evidence and approvals; it does not execute Sculta, Three.js, GSAP, Remotion or agent work.
