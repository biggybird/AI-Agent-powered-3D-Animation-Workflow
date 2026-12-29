# External Skill Integration

## Why this document exists

This repository contains workflow skills under `.agents/skills/`. Those files instruct an AI agent how to run the project. They do **not** bundle every external skill or tool named in the workflow.

The repository now bundles Sculta and Shot Director skill instructions. The Sculta executable/MCP server and the Three.js, GSAP and Remotion runtime packages remain external dependencies. The `shot-direction` skill is a local adapter for the bundled Shot Director skill.

## Two layers

| Layer | What it contains | Who provides it |
|---|---|---|
| Repository workflow skills | Project-specific instructions, sequencing, validation, handoffs | This repository |
| Bundled skill instructions | Specialist guidance and documented workflows under `.agents/skills/` | This repository |
| External runtimes and packages | Executables, MCP servers, libraries and render dependencies | User's environment or project dependencies |

Do not copy a skill's name into the local catalog and assume it is installed. Do not create a fake local replacement for a missing external dependency.

## Required external discovery

At project start, the agent should:

1. Use the current agent platform's documented skill/tool discovery mechanism.
2. Search for the required external skill by its actual name and reasonable aliases.
3. Read the skill's complete instructions and any referenced examples.
4. Identify how the skill is invoked, what input it expects, what output it returns, and what it cannot do.
5. Record the discovered name, status, invocation method, version (if available), input/output contract, and test result in `production/tool-inventory.md`.
6. Invoke the skill only through that documented interface.
7. Preserve source output and validate it before passing it to the next stage.

The discovery mechanism differs between agent products. This repository intentionally does not prescribe a made-up CLI command or API.

## External skills in this workflow

| External skill/tool | Workflow stage | Expected use |
|---|---|---|
| Sculta skill (bundled) | Asset creation | Model props, environment pieces and supported static geometry; runtime remains external |
| Shot Director skill (bundled) | Cinematography | Plan shots and camera language; return a shot plan for Three.js implementation |
| Blocky Story Animation (bundled adapter) | Story production | Character sheets, expressive faces, beat-timed gestures, camera tracking, sound planning and QA from the supplied Roblox-style package |
| Style Sampling | Visual development | Analyze permitted references and create a consistent visual direction |
| Universal Video Reference Analysis (bundled) | Reference analysis | Analyze accessible user-provided video files or public URLs; create timestamped shot and style blueprints with explicit access and evidence limits |
| Reverse Any Video | Optional reference analysis | Use only when its actual skill file and dependencies are available; do not assume universal URL access |
| Still-to-Film | Motion development | Propose motion from still-image references |
| Viral Animated Shorts 3D (bundled) | Short-form storytelling | Build original 2D-character-in-3D shorts with reference measurement and visual QA |
| Hyperframes | Composition support | Use only if its capabilities fit the verified Remotion/compositing workflow |
| Three.js exporters | Asset handoff | Export only formats and structures supported by the installed exporter and actual loader |

Sculta and Shot Director are the preferred core specialists. Blocky Story Animation and Viral Animated Shorts 3D are bundled optional specialists; use them only when the brief benefits from their style or production methods.

## Shot Director handoff

The actual Shot Director skill is bundled at `.agents/skills/shot-director/SKILL.md`; its reference files belong beside it. The project adapter `.agents/skills/shot-direction/SKILL.md` applies that skill to this workflow:

1. Read the bundled Shot Director instructions and relevant references.
2. Give it the approved script/storyboard, scene context, character positions, style, aspect ratio, and timing.
3. Request shot purpose, framing, angle, composition, camera movement, duration, subject visibility, and continuity.
4. Save the resulting shot plan in `production/shot-list.md`.
5. Get approval when configured.
6. Implement the approved camera plan in Three.js and inspect preview frames.

Use [Shot Director example handoff](shot-director-example.md) as a practical example of translating shot direction into camera work.

## Missing skill behavior

If a required external skill is not installed:

- Mark it as `missing` in the tool inventory.
- Stop before claiming that stage is complete.
- Explain what is blocked in plain language.
- Ask whether the user wants to install the dependency or approve a fallback.
- Do not install packages, plugins, or skills without permission.

## Example tool inventory entry

Adapt this template using observed facts. Never fill it with guessed values.

```yaml
- name: Shot Director
  source: external-agent-skill
  status: discovered # discovered | missing | blocked | tested
  invocation: "<documented invocation method>"
  version: "<reported version or unknown>"
  input_contract: "<actual required inputs>"
  output_contract: "<actual returned format>"
  test:
    status: not-run
    notes: ""
```
