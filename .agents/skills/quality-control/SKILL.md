---
name: quality-control
description: Performs technical, visual, continuity, audio, and delivery checks on an animation project.
---

# Quality Control

## Purpose
Verify project integrity and report known issues before delivery.

## Inputs
Project configuration, source files, asset manifest, renders, and production reports.

## Procedure
1. Validate configuration and manifests.
2. Check required files, asset paths, and unique IDs.
3. Run available parsers, builds, and media probes.
4. Inspect representative frames and transitions.
5. Review identity, style, camera framing, motion, and lighting continuity.
6. Check audio when applicable.
7. Mark each check passed, failed, not-run, or not-applicable.
8. Create a prioritized issue list and recheck after fixes.

## Outputs
production/quality-report.md, issue list, and delivery checklist.

## Acceptance checks
- [ ] Technical checks are evidence-based.
- [ ] Visual checks cover representative shots.
- [ ] Unperformed checks are marked not-run.
- [ ] Delivery claims match verified results.
