---
name: visual-qa
description: Runs the repository's visual quality review and release gate for Three.js/Remotion animation projects.
---

# Visual QA specialist

## Inputs
Read the approved brief, project config, shot list, asset and character manifests, final renders, preview video, diagnostic frame images and the current `production/qa/visual-report.json`.

## Workflow
1. Run `python tools/make_diagnostics.py projects/<project-id> --update-report` to extract full-resolution diagnostic frames, a contact sheet and manifest from the render. Use `--frame` for exact shot boundaries. Then run `python tools/qa_checks.py projects/<project-id>` after final renders exist; supply `--repeat-render` evidence for the determinism check and repeated `--render` arguments to cover every configured format.
2. Inspect every diagnostic frame at intended display size, including first/middle/last frames and each shot transition. Record frame checks with existing evidence paths.
3. Watch the complete preview once at normal speed, then scrub action and camera transitions.
4. Review character identity, expression readability, pose continuity, foot contact, limb intersections, camera continuity, flicker/freeze and asset visibility.
5. Compare every shot against the storyboard, character/asset manifests and brief.
6. Log issues with severity, frame/time, evidence image path, description, likely cause, proposed correction and retest status.
7. Fix Critical/Major issues or failed automated checks, rerender affected outputs, rerun `qa_checks.py` and the affected reviews, and watch the full revised preview again.
8. Record `human_review` reviewer, date, target size and verdict. Only use pass/pass-with-notes when all required automated checks passed and no unresolved Critical/Major finding remains.
9. Run `python tools/validate_visual_qa.py projects/<project-id>` and require exit code 0 before `production_orchestrator.py complete qa-delivery`.

## Automated checks
`tools/qa_checks.py` records five objective checks in the schema-version-2 report: `media_metadata` (ffprobe), `format_match` (configured resolution coverage, FPS and duration), `blank_frames` (sampled luminance range; fails when at least 90% of sampled frames are blank), `missing_assets` (manifest and character-registry file paths) and `determinism` (decoded-frame hash comparison with a repeat render). Missing a repeat render leaves determinism `not-run`, which is incomplete rather than passed.

## Release rules
- Never mark a frame passed unless its image was actually opened and inspected.
- Never claim automated visual detection. Automated tools check metadata, sampled luminance, referenced files and repeat-render decoded frame hashes only.
- Missing render, missing diagnostic frame evidence, failed automated checks or unreviewed motion checks means QA is incomplete or failed.
- `production_orchestrator.py complete qa-delivery` invokes the validator; a non-zero exit blocks completion even if approval and output files exist.
- Append retry attempts to `retry_log`; the validator enforces at most 2 recorded attempts per check. Do not reset the report to hide failures.
- Preserve evidence paths, tool versions and honest limitations in the report.
