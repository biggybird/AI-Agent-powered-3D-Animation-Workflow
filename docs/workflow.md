# Production Workflow

Follow the project's preferred pipeline. Blender and Blender Python are not used.

1. **Intake:** analyze the creative brief and write `production/brief.md`.
2. **Discovery:** inspect repository adapters and separately discover installed external skills/tools, including Sculta and Shot Director. Read their actual instructions, examples, invocation methods, versions, and limits. Record results in `production/tool-inventory.md`.
3. **Configuration:** generate and validate `project.config.json`; record assumptions.
4. **Pre-production:** create story, script, storyboard, shot list, asset manifest, and dependency-aware task plan.
5. **Sculta:** invoke the actual installed Sculta skill/tool to create canonical 3D cartoon characters; verify its real export formats.
6. **Three.js:** import the verified character assets and build reusable environments, props, materials, lights, and scene layouts.
7. **Shot Director:** invoke the actual installed Shot Director skill using its documented interface. Preserve its output, approve the shot plan, and translate it into Three.js camera positions, targets, movement, and timing.
8. **GSAP + Three.js:** animate supported character controls, props, and cameras with reusable, deterministic timelines.
9. **Remotion:** integrate the Three.js scenes, assemble shots and audio, render a preview, inspect it, then export the final MP4.
10. **QA and delivery:** verify media properties, preserve editable source and reusable assets, and write a completion report.

## Repository adapters and external skills

The skills under `.agents/skills/` explain how this repository expects each stage to be performed. They do not bundle the external skills/tools named in those instructions. In particular, `shot-direction` is an adapter for the user's separately installed Shot Director skill.

The agent must discover external skills from the target agent environment, read their instructions, and invoke them only through their documented interface. Do not invent commands, classes, APIs, or output formats.

See:
- [External skill integration](external-skill-integration.md)
- [Shot Director example handoff](shot-director-example.md)

Use optional supporting skills only when installed and relevant. Do not assume asset formats or tool integrations are compatible without testing.

On resume, read `project.config.json`, `production/state.json`, the task plan, and latest reports. Verify files before trusting recorded completion.
