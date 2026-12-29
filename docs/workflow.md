# Production Workflow

Follow the project's preferred pipeline. Blender and Blender Python are not used.

1. **Intake:** analyze the creative brief and write `production/brief.md`.
2. **Discovery:** inspect installed skills, Sculta, Three.js, Shot Director, GSAP, Remotion, versions, runtimes, and limits. Test important handoffs and write `production/tool-inventory.md`.
3. **Configuration:** generate and validate `project.config.json`; record assumptions.
4. **Pre-production:** create story, script, storyboard, shot list, asset manifest, and dependency-aware task plan.
5. **Sculta:** create canonical 3D cartoon characters and verify their actual export formats.
6. **Three.js:** import the verified character assets and build reusable environments, props, materials, lights, and scene layouts.
7. **Shot Director:** plan cinematography and translate the approved shot plan into Three.js camera positions, targets, movement, and timing.
8. **GSAP + Three.js:** animate supported character controls, props, and cameras with reusable, deterministic timelines.
9. **Remotion:** integrate the Three.js scenes, assemble shots and audio, render a preview, inspect it, then export the final MP4.
10. **QA and delivery:** verify media properties, preserve editable source and reusable assets, and write a completion report.

Use optional supporting skills only when installed and relevant. Do not assume asset formats or tool integrations are compatible without testing.

On resume, read `project.config.json`, `production/state.json`, the task plan, and latest reports. Verify files before trusting recorded completion.
