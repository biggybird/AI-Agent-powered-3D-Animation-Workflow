# Preflight

`tools/preflight.py` checks that the repository and an optional generated project workspace are ready before production. It uses only the Python standard library and never installs packages.

## Repository checks

- Python 3.10 or newer.
- Required repository files, including the production state schema, orchestrator, asset/character validators and visual QA tools.
- Required bundled skills under `.agents/skills/`.
- Exact version pins for Three.js, GSAP, Remotion, React and React Three Fiber in `templates/runtime/package.json`.
- Lockfile root dependencies matching the pinned `package.json`.

## External tool checks

The tool reports availability and versions for Node.js, npm, FFmpeg, ffprobe and Sculta. Missing external tools are warnings because they remain environment dependencies. Sculta must also be verified as an executable or MCP server before asset creation; `SCULTA_BIN` can point to a non-PATH executable for this check.

## Project checks

With `--project <dir>`, preflight validates `project.config.json`, runs the orchestrator's state validation and evidence verification, checks required planning files and warns when `node_modules` is not installed. It does not run final-render QA or treat a scaffold report as reviewed.

## CLI

```bash
python tools/preflight.py
python tools/preflight.py --project projects/<project-id>
python tools/preflight.py --project projects/<project-id> --report projects/<project-id>/production/tool-inventory.md
python tools/preflight.py --json .tmp/preflight.json
python tools/preflight.py --strict
python tools/preflight.py --skip-external
```

- Default: errors exit non-zero; warnings do not.
- `--strict`: warnings also exit non-zero.
- `--skip-external`: omit Node, npm, FFmpeg and Sculta checks (useful in minimal CI).
- `--report`: write a Markdown tool inventory suitable for `production/tool-inventory.md`.
- `--json`: write the raw check results.

A passing preflight does not prove asset export, rendering or visual quality; those require real stage tests and evidence.
