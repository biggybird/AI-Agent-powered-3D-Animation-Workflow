# Production Workflow

Follow the project's preferred pipeline. Blender and Blender Python are not used.

1. **Intake:** analyze the creative brief and write `production/brief.md`.
2. **Discovery:** read the bundled Sculta, Shot Director and 3D workflow skills under `.agents/skills/`. Separately verify the Sculta runtime/MCP server and Three.js, GSAP and Remotion packages. Record versions, invocation methods and limits in `production/tool-inventory.md`.
3. **Configuration:** generate and validate `project.config.json`; record assumptions.
4. **Pre-production:** create story, script, storyboard, shot list, asset manifest, and dependency-aware task plan.
5. **Sculta:** invoke the actual installed Sculta skill/tool to create canonical 3D cartoon characters; verify its real export formats.
6. **Three.js:** import the verified character assets and build reusable environments, props, materials, lights, and scene layouts.
7. **Shot Director:** invoke the actual installed Shot Director skill using its documented interface. Preserve its output, approve the shot plan, and translate it into Three.js camera positions, targets, movement, and timing.
8. **GSAP + Three.js:** animate supported character controls, props, and cameras with reusable, deterministic timelines.
9. **Remotion:** integrate the Three.js scenes, assemble shots and audio, render a preview, inspect it, then export the final MP4.
10. **QA and delivery:** verify media properties, preserve editable source and reusable assets, and write a completion report.

## Repository adapters and external skills

The repository bundles the Sculta and Shot Director skill instructions, the end-to-end no-Blender workflow and the blocky-story adapter. The Sculta executable/MCP server and Three.js, GSAP and Remotion runtime packages remain external dependencies. The `shot-direction` skill is the project adapter for the bundled Shot Director skill.

The agent must read local skills from `.agents/skills/`, verify the external runtimes, and invoke tools only through documented interfaces. Do not invent commands, classes, APIs, or output formats.

See:
- [External skill integration](external-skill-integration.md)
- [Shot Director example handoff](shot-director-example.md)
- [Roblox-style skill audit](roblox-style-skill-audit.md)

Use optional supporting skills only when installed and relevant. Do not assume asset formats or tool integrations are compatible without testing.

On resume, read `project.config.json`, `production/state.json`, the task plan, and latest reports. Verify files before trusting recorded completion.
