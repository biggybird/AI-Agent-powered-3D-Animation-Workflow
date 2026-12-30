# Generated Project Structure

    my-animation/
    ├── project.config.json
    ├── package.json
    ├── package-lock.json
    ├── tsconfig.json
    ├── README.md
    ├── characters/
    │   ├── README.md
    │   └── _template/
    │       └── character.json
    ├── assets/
    │   ├── README.md
    │   ├── source/
    │   └── exports/
    ├── public/
    │   ├── README.md
    │   └── assets/
    ├── production/
    │   ├── brief.md
    │   ├── assumptions.md
    │   ├── tool-inventory.md
    │   ├── state.json
    │   ├── story.md
    │   ├── script.md
    │   ├── shot-list.md
    │   ├── asset-manifest.json
    │   ├── character-registry.json
    │   ├── render-bridge-report.md
    │   ├── completion-report.md
    │   ├── storyboard/
    │   └── qa/
    │       ├── technical-report.md
    │       └── visual-report.json
    ├── src/
    │   ├── README.md
    │   ├── scenes/
    │   ├── animation/
    │   └── remotion/
    ├── tools/
    │   └── render_all.mjs
    └── renders/
        ├── README.md
        ├── preview/
        └── final/

`project.config.json` uses the same paths as the task graph and QA tools: previews live under `renders/preview/` and final renders under `renders/final/`. Its `video.output_formats` and `video.fps` determine the `post-production` output filenames, and its `workflow.approval_checkpoints` determine which generated tasks require approval.

Adapt to selected tools. Do not create empty directories or duplicate large assets without a reason. Prefer relative paths.
