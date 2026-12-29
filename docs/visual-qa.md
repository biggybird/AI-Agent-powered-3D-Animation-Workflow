# Visual QA and release gate

The visual QA stage combines technical metadata checks with explicit frame-by-frame and motion review. It does not pretend a script can judge whether a character looks good.

## Review sequence

1. Render a short diagnostic video and selected frames at the intended output resolution.
2. Probe codec, dimensions, frame rate, duration and audio presence with ffprobe.
3. Review the first, middle, last and action-transition frames. Add entries for every important shot boundary.
4. Watch the complete preview at normal speed, then scrub key actions.
5. Review identity/wardrobe, pose continuity, foot contact, limb intersections, camera continuity, flicker/freeze and asset visibility.
6. Record defects with severity, frame/time, evidence path, description, proposed fix and retest result.
7. Resolve Critical/Major findings and rerun the review.

## Commands

Validate the report and recorded verdict:

~~~bash
python tools/validate_visual_qa.py projects/<project-id>
~~~

Probe the default preview with FFmpeg's ffprobe:

~~~bash
python tools/validate_visual_qa.py projects/<project-id> --probe
~~~

Use another render:

~~~bash
python tools/validate_visual_qa.py projects/<project-id> --probe --render renders/preview/shot-01.mp4
~~~

The probe prints metadata. It does not rewrite the JSON report.

## Severity

- Critical: corrupt render, unsafe content, wrong core message/asset, missing required rights/consent or disclosure.
- Major: visible identity drift, broken pose, harmful foot sliding, limb intersection, bad camera continuity, missing key asset, repeated flicker/freeze.
- Minor: small background artifact not visible at intended viewing size.
- Observation: non-blocking note.

## Honest boundaries

The validator checks report structure and can read video metadata through ffprobe. It does not watch video, inspect pixels, detect visual defects, evaluate aesthetics or verify licenses. A reviewer must actually inspect referenced frames and the full preview before setting statuses to pass. A passing report is evidence of a recorded review, not proof of automated visual inspection.
