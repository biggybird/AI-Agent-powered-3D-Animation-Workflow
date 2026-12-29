# Bulk skill importer

Import complete skill packages in batches instead of creating one GitHub file per skill.

## Quick start

Requirements: Python 3.10+ and internet access. No third-party Python packages are required.

From the repository root:

```bash
python tools/import_skills.py --dry-run
python tools/import_skills.py
```

The default manifest is `tools/skill-sources.json`. Each source pins a repository to a ref (prefer an immutable commit SHA), identifies the skills directory, and can optionally include or exclude specific skill folders.

## What it does

- Downloads each source repository archive once per source.
- Discovers valid skill folders containing `SKILL.md`.
- Preserves the complete runtime skill folder, including references, scripts, assets, and other support files.
- Supports nested skill roots, so sources can be curated by department.
- Excludes repository-only `EVAL.md` scoring guides from runtime imports.
- Skips existing local skill folders unless `--overwrite` is supplied.
- Rejects archive paths that could escape the destination directory.
- Records per-file SHA-256 hashes and import outcomes in `tools/skill-import-report.json`.
- Regenerates the marked imported-skills section in `.agents/skills/README.md`.
- Returns a non-zero exit code if a source download fails.

## Import a single source on demand

```bash
python tools/import_skills.py --source CloudAI-X/threejs-skills --ref 0e181866f095b5f06d005133876e926515390d95
```

Optional folder selection:

```bash
python tools/import_skills.py --source OWNER/REPO --ref COMMIT_SHA --skills skill-a skill-b
```

Use `--overwrite` only when intentionally refreshing local copies. Review the diff and generated report before committing. The importer copies skill instructions and assets; it does not install or execute external tools referenced by those skills.

## Adding more sources

Edit `tools/skill-sources.json` and add another source object. Use a pinned commit SHA for reproducibility. Set `skills_root` to the directory containing the selected skill folders, including nested paths such as `skills/production/audio-craft`. Leave `include` empty to discover all valid skills under that root, or list exact folder names to import only selected skills. Keep source licenses in the repository when redistributing imported packages.


## Validate imported and local skills

Run the validator after importing or editing skills:

```bash
python tools/validate_skills.py
```

It uses only the Python standard library and checks:
- Required `SKILL.md` frontmatter fields (`name` and `description`).
- Skill folder naming and agreement between folder name and metadata name.
- Duplicate metadata names.
- Broken relative Markdown links and image references within each skill package.
- Local links and symlinks that escape the skill package.
- Import manifest JSON structure, repository identifiers, pinned 40-character commit SHAs and safe skill roots.

GitHub Actions runs the same validator on relevant pushes, pull requests and manual dispatches. Warnings are reported separately from errors; the default CI policy fails on errors.


## Preflight, orchestrator and docs validation

```bash
python tools/preflight.py
python tools/production_orchestrator.py validate --state projects/<id>/production/state.json
python tools/test_production_orchestrator.py
python tools/validate_docs.py
```

- `preflight.py` checks repository integrity, pinned runtime dependencies, required skills and external tool availability, and optionally a generated project.
- `production_orchestrator.py` validates the v2 task graph, enforces approvals, records evidence when completing tasks and verifies completed artifacts.
- `validate_docs.py` checks local Markdown links, duplicated paragraphs and literal escaped headings across repository documentation.


## Visual QA tools

```bash
python tools/make_diagnostics.py projects/<id> --update-report
python tools/qa_checks.py projects/<id> --repeat-render renders/final/final-16x9-repeat.mp4
python tools/validate_visual_qa.py projects/<id>
python tools/test_visual_qa.py
python tools/test_make_diagnostics.py
```

- `make_diagnostics.py` extracts full-resolution diagnostic frames, a tiled contact sheet and a JSON manifest from a rendered video; `--update-report` replaces `visual.frame_checks` with unreviewed entries for those frames.
- `qa_checks.py` records schema-v2 automated checks in `production/qa/visual-report.json`: ffprobe metadata, configured-format coverage, sampled near-blank frame detection, referenced asset existence and decoded-frame determinism against a repeat render.
- `validate_visual_qa.py` validates the report structure and returns 0 only when automated checks, human frame/motion review, recorded verdict and required evidence are complete. It returns 2 for incomplete reports and 1 for failures or invalid structure.
- `production_orchestrator.py complete qa-delivery` invokes the validator as a release gate.
