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
