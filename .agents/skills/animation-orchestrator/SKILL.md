---
name: animation-orchestrator
description: Coordinates an end-to-end animation project using the universal workflow, task graph, approvals, and delivery checks.
---

# Animation Orchestrator

## Purpose
Own project lifecycle and coordination. Delegate focused procedures to specialist skills when available.

## When to use
New animation projects, major revisions, resume requests, and final delivery.

## Inputs
Creative brief, root instructions, existing configuration/state, available skills, and verified tool inventory.

## Procedure
1. Read root instructions and inspect the project.
2. Analyze the brief and create production/brief.md.
3. Inspect tools and write production/tool-inventory.md.
4. Generate and validate project.config.json.
5. Build a dependency-aware task graph and production plan.
6. Invoke relevant specialist skills.
7. Enforce approvals and isolated task outputs.
8. Integrate results, run QA, and prepare delivery report.

## Outputs
Project configuration, production plan, task state, integrated project, QA report, and delivery summary.

## Acceptance checks
- [ ] Tasks have inputs, outputs, dependencies, and acceptance checks.
- [ ] Parallel tasks do not write overlapping paths.
- [ ] Approval checkpoints are respected.
- [ ] Completion claims match verified outputs.
