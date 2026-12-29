# Agent Compatibility

The root instructions.md is the universal entry point. Skills use the SKILL.md convention under .agents/skills/<skill-name>/.

Agent environments have different discovery conventions. The existence of .agents/skills/ does not guarantee automatic discovery by every agent.

If skills are not discovered:
1. Point the agent to instructions.md.
2. Point it to relevant SKILL.md files.
3. Follow the target agent's documented project-instruction and skill format.
4. Keep these files as the canonical source.

Adapters should contain only agent-specific setup notes. Do not claim compatibility until discovery and a small workflow test succeed.
