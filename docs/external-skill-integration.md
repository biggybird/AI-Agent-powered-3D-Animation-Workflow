# External Skill Integration

## Why this document exists

This repository contains workflow skills under `.agents/skills/`. Those files instruct an AI agent how to run the project. They do **not** bundle every external skill or tool named in the workflow.

For instance, the repository's `shot-direction` skill is a local adapter. The user's installed Shot Director skill is a separate dependency.

## Two layers

| Layer | What it contains | Who provides it |
|---|---|---|
| Repository workflow skills | Project-specific instructions, sequencing, validation, handoffs | This repository |
| External skills and tools | Specialized capabilities and their own invocation interfaces | User's AI-agent environment or project dependencies |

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
| Sculta | Character creation | Generate the character and inspect its supported geometry, materials, rigging, and export |
| Shot Director | Cinematography | Plan shots and camera language; return a shot plan for Three.js implementation |
| Style Sampling | Visual development | Analyze permitted references and create a consistent visual direction |
| Reverse Any Video | Reference analysis | Extract shot structure, pacing, and visual patterns from a supplied reference |
| Still-to-Film | Motion development | Propose motion from still-image references |
| Viral Animated Shorts 3D | Short-form storytelling | Support pacing, hooks, and scene structure for short videos |
| Hyperframes | Composition support | Use only if its capabilities fit the verified Remotion/compositing workflow |
| Three.js exporters | Asset handoff | Export only formats and structures supported by the installed exporter and actual loader |

Only Sculta and Shot Director are named as preferred specialized skills in the core pipeline. The others are optional and must not be forced into every project.

## Shot Director handoff

The repository adapter `.agents/skills/shot-direction/SKILL.md` owns the project-side handoff:

1. Discover and read the external Shot Director skill.
2. Send it the approved script/storyboard, scene context, character positions, style, aspect ratio, and timing.
3. Request shot purpose, framing, angle, composition, camera movement, duration, subject visibility, and continuity.
4. Preserve the returned source output.
5. Normalize the direction into `production/shot-list.md`.
6. Get approval when configured.
7. Implement the approved camera plan in Three.js and inspect preview frames.

Use [Shot Director example handoff](shot-director-example.md) as a conceptual example only. Adapt it to the external skill's actual interface and output schema.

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
