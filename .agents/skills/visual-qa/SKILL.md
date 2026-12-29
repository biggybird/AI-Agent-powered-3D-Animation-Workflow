---
name: visual-qa
description: Runs the repository's visual quality review and release gate for Three.js/Remotion animation projects.
---

# Visual QA specialist

## Inputs
Read the approved brief, project config, shot list, asset and character manifests, preview render, diagnostic frames and current QA report.

## Workflow
1. Render the diagnostic frame set and a complete short preview.
2. Run ffprobe for technical metadata if installed.
3. Inspect every diagnostic frame at intended display size, including first/middle/last frames and each shot transition.
4. Watch the complete preview once at normal speed, then scrub action and camera transitions.
5. Review character identity, expression readability, pose continuity, foot contact, limb intersections, camera continuity, flicker/freeze and asset visibility.
6. Compare every shot against storyboard, character/asset manifests and brief.
7. Log issues with severity, frame/time, evidence image path, description, likely cause, proposed correction and retest status.
8. Fix Critical/Major issues, rerender affected shots, perform delta review and watch the full revised preview again.
9. Only set verdict to pass/pass-with-notes when all required checks have been reviewed and no unresolved Critical/Major finding remains.

## Release rules
- Never mark a frame passed unless its image was actually opened and inspected.
- Never claim automated visual detection. The validator checks report structure and optional ffprobe metadata only.
- Missing render, missing diagnostic frame evidence or unreviewed motion checks means QA is incomplete.
- A successful static validator is not production approval.
- Preserve evidence paths and tool versions in the report.
