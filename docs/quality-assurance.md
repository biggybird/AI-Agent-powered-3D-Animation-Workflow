# Quality Assurance

## Technical checks
- Parse configuration and structured manifests.
- Validate source files with available build or lint tools.
- Check asset paths and unique scene, shot, and character IDs.
- Verify render exit status and output file size.
- Probe or open final media and confirm dimensions, frame rate, duration, and audio streams.

## Visual checks
Inspect representative frames and transitions for character identity drift, style mismatch, broken geometry or textures, camera clipping, poor framing, unintended intersections, unclear timing, continuity errors, and lighting discontinuity.

## Audio checks
When audio is required, confirm tracks are present, synchronized, and free of unintended clipping, silence, abrupt cuts, or gaps. Listen to representative sections when possible.

## Reporting
Mark each check passed, failed, not-run, or not-applicable. Include evidence or a short explanation. Automated checks cannot fully prove subjective visual quality.

`production/qa/visual-report.json` (schema version 2) separates `technical` probe data, `automated` checks, `visual` frame/motion review, `human_review`, `not_run` items with reasons, `retry_log` entries and explicit `limitations`. Generate reviewable stills, a contact sheet and a frame manifest with `python tools/make_diagnostics.py projects/<project-id> --update-report`; the contact sheet is an overview and each full-resolution frame still requires inspection.

Run `python tools/qa_checks.py projects/<project-id> --repeat-render <second-render>` after final renders exist. It records five required automated checks: ffprobe metadata, configured-format resolution/FPS/duration coverage, sampled blank-frame ratio detection, referenced asset-file existence and decoded-frame determinism against a repeat render. Missing a repeat render leaves determinism `not-run`, so the report is incomplete.

After recording real human review, run `python tools/validate_visual_qa.py projects/<project-id>`. Exit `0` means every automated and visual check passed with a recorded human verdict; `2` means incomplete/unreviewed/not-run evidence; `1` means a failure, structural error, open Critical/Major finding or revise/reject verdict.

## Repair, retry and release
- Failed automated checks, failed frame/motion checks and Critical/Major findings block approval. Fix the cause, rerender affected outputs and rerun the affected checks.
- Append each repair attempt to `retry_log` with attempt number, check, action and result. At most 2 attempts per check are allowed; duplicate attempt numbers or a third attempt fail validation.
- A repair invalidates prior visual evidence for the affected shot; review changed frames and watch the full revised preview again.
- `python tools/production_orchestrator.py complete qa-delivery` invokes the validator and blocks completion on any non-zero exit. After completion, changing artifacts fails `verify` evidence checks until the task is reopened and re-completed.
- Detailed commands and report fields are in [Visual QA](visual-qa.md).
