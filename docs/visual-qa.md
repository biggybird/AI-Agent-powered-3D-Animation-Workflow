# Visual QA and release gate

Visual QA separates four kinds of evidence: automated checks, technical media probes, human frame/motion review, and explicit not-run items. The tools record and validate that evidence; they do not pretend a script can judge whether a character looks good.

## Report structure (schema version 2)

`production/qa/visual-report.json` contains:

| Section | Purpose |
| --- | --- |
| `technical` | ffprobe result for the primary render: codec, dimensions, FPS, duration, frame count and audio presence. |
| `automated` | Status, tool, timestamp, required check statuses and supporting details from `tools/qa_checks.py`. |
| `visual` | Human-reviewed frame evidence and motion checks plus findings. |
| `human_review` | Reviewer, date, target size and final verdict (`not-reviewed`, `pass`, `pass-with-notes`, `revise`, `reject`). |
| `not_run` | Checks not executed, each with a non-empty check name and reason. |
| `retry_log` | Bounded repair attempts with attempt number, check, action and result. |
| `limitations` | Human-readable scope limits of the review. |

Required automated checks are `media_metadata`, `format_match`, `blank_frames`, `missing_assets` and `determinism`. Each status is `pass`, `fail` or `not-run`; the section status is `passed`, `failed`, `incomplete` or `not-run`.

## Automated final-render checks

Run from the repository root after producing final renders:

```bash
python tools/qa_checks.py projects/<project-id>
python tools/qa_checks.py projects/<project-id> --repeat-render renders/final/final-16x9-repeat.mp4
python tools/qa_checks.py projects/<project-id> --render renders/final/final-16x9.mp4 --render renders/final/final-9x16.mp4 --repeat-render renders/final/final-16x9-repeat.mp4
```

Without `--render`, the tool discovers `renders/final/final-<tag>[-60fps].mp4` for every configured format at the configured FPS (`-60fps` is used when `video.fps` is 60). `--render` can be repeated; all configured formats must be covered by the provided renders. Paths must stay inside the project.

What each check proves:

- `media_metadata`: ffprobe opens each render and records codec, width, height, FPS, duration, frame count and audio presence.
- `format_match`: each render matches a configured format's canonical resolution (16:9 = 1920×1080, 9:16 = 1080×1920, 1:1 = 1080×1080), configured FPS (±0.01) and configured duration (±0.25 seconds), and every configured format is present.
- `blank_frames`: FFmpeg samples two 64×36 grayscale frames per second. A render fails when at least 90% of sampled frames are near-uniform or near-black; sample indexes and the blank ratio are recorded so brief intentional fades are not mistaken for a blank render.
- `missing_assets`: every `exported_file` and non-null `source_file` in `production/asset-manifest.json` exists, and every file referenced by registered character definitions exists.
- `determinism`: FFmpeg compares sampled decoded-frame MD5 sequences between the render and a repeat render of the same composition and settings. Supply one repeat render (checked against the first render) or one per render. Without a repeat render this check stays `not-run`, so QA is incomplete.

Exit codes: `0` all automated checks passed, `2` incomplete because at least one check is `not-run` and none failed, `1` at least one check failed. The tool writes `technical`, `automated` and the `automated.*` entries in `not_run`; it never edits `visual`, `human_review`, `retry_log` or `limitations`.

## Diagnostic frames and contact sheet

Generate representative full-resolution stills, a tiled contact sheet and a manifest from a rendered video:

```bash
python tools/make_diagnostics.py projects/<project-id>
python tools/make_diagnostics.py projects/<project-id> --video renders/final/final-16x9.mp4 --frame 0 --frame 30 --frame 60 --update-report
```

Without `--video`, the tool uses the report's `render_file` (or the first existing configured final render). Default sampling selects six evenly spaced frames from first to last; use repeated `--frame` for exact zero-based frames, `--count` to change the default sample count and `--columns` to set contact-sheet columns. Outputs go to `renders/preview/diagnostics/<video-stem>/`: `frame-#####.png`, `contact-sheet.png` and `manifest.json` with probe metadata, frame/time/image mappings and grid layout.

`--update-report` replaces `visual.frame_checks` with `not-reviewed` entries for the new frames while preserving motion checks, findings and human review fields. It never marks frames as passed and invalidates any earlier frame review. Use the contact sheet for an overview, but inspect each full-resolution frame before recording a verdict.

## Human review sequence

1. Render the complete composition and any needed diagnostic frames. Run `python tools/make_diagnostics.py projects/<project-id> --update-report` to extract frames, contact sheet and manifest at intended output resolution.
2. Run `python tools/qa_checks.py projects/<project-id>` with repeat render evidence.
3. Run `python tools/validate_visual_qa.py projects/<project-id> --probe` if you want an independent technical probe printed to the console.
4. Inspect every referenced diagnostic frame image yourself, then record `frame_checks` statuses. A `pass` frame requires an existing image inside the project.
5. Watch the complete preview at normal speed, then scrub key actions.
6. Record identity/wardrobe, pose continuity, foot contact, limb intersections, camera continuity, flicker/freeze and asset visibility in `motion_checks`.
7. Log findings with severity, frame/time, evidence path, description, proposed fix and retest result.
8. Record `human_review` reviewer, date, target size and verdict. Set `pass` or `pass-with-notes` only when every required automated check passed and no Critical/Major finding remains open.
9. Run `python tools/validate_visual_qa.py projects/<project-id>`.

The validator exits `0` only for a fully recorded approval, `2` for an incomplete report (unreviewed visual checks, incomplete/not-run automated checks, missing technical probe or no human verdict), and `1` for structural errors, failed checks, failed frames/motion, open Critical/Major findings or a `revise`/`reject` verdict. `--probe` prints metadata and does not rewrite the report.

## Retry and recovery rules

- Fix every failed automated check, eyeball failure or Critical/Major finding before requesting another human review. Rerender the affected composition and regenerate the diagnostic frames.
- Append one `retry_log` entry for each repair attempt: `attempt` (1 or 2), `check`, `action` and `result` (`passed`, `failed` or `pending`). The validator rejects duplicate attempt numbers and any check exceeding the bound of 2 recorded attempts.
- After a repair, rerun `qa_checks.py`, the technical probe, the affected frame checks and a full-speed watch of the revised preview. Do not reset the report to the template and discard failed history.
- If a check still fails after 2 attempts, stop, document the blocker in `production/state.json`, and resolve the cause before final delivery. If artifacts change after a passing review, reopen `qa-delivery`, rerun the checks and review again.

## Orchestrator release gate

`production_orchestrator.py complete qa-delivery` runs `tools/validate_visual_qa.py` before recording evidence. Any non-zero exit blocks completion, even when the delivery approval is recorded and output files exist. `qa-delivery` declares `production/qa/visual-report.json` as an output so the approved evidence is checksummed with the other delivery artifacts. Completing a task whose outputs include `production/qa/visual-report.json` triggers the same gate.

## Severity

- Critical: corrupt render, unsafe content, wrong core message/asset, missing required rights/consent or disclosure.
- Major: visible identity drift, broken pose, harmful foot sliding, limb intersection, bad camera continuity, missing key asset, repeated flicker/freeze.
- Minor: small background artifact not visible at intended viewing size.
- Observation: non-blocking note.

## Honest boundaries

`qa_checks.py` and the validator do not watch video, judge acting, evaluate aesthetics, verify rights or prove that a human actually looked at an image. Blank-frame sampling and decoded-frame hashes can catch specific mechanical failures, not subjective visual defects. A passing report is recorded evidence for review, not proof of automated visual inspection.
