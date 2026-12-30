# AI-Agent-powered-3D-Animation-Workflow
## Project context, progress, and remaining roadmap

**Repository:** https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow  
**Snapshot date:** 30 December 2026  
**Status:** P1.4 and P1.5 are merged and CI-verified. Audit remediation Phases 0–4 (workflow enforcement, asset boundary, visual QA release gate, diagnostic frames/contact sheet) are implemented, validated locally and pushed through `300f530`; CI results for those later commits are not recorded in this snapshot. The workflow is still not self-sufficient end to end.

---

## 1. Project purpose

This repository is an AI-agent-operated workflow framework for producing 3D cartoon videos. It is intended to let an AI coding/production agent take a creative brief, plan a story, create or integrate assets, direct shots, animate scenes, render videos, and verify the outputs.

The target visual direction includes **2D stickmen inside a 3D world**, with room for broader 3D cartoon characters and scenes.

The preferred production pipeline is:

```text
Creative brief
    ↓
Story / script / shot planning
    ↓
Asset creation or import (Sculta where suitable)
    ↓
Three.js scene construction
    ↓
Shot Director / camera planning
    ↓
GSAP + Three.js animation
    ↓
Remotion composition and rendering
    ↓
MP4 outputs + technical and visual QA
```

The repo is a **workflow and skill framework**, not a standalone animation application. It does not bundle an AI model, Sculta runtime/MCP server, Three.js, GSAP, Remotion, or a complete rendering environment. It relies on an AI agent and external tools/runtime dependencies.

### Architecture principles

- Separate creative planning, assets, cinematography, animation, rendering, and QA.
- Prefer programmatic production over routine GUI clicking.
- Do not pretend a stage ran when it was skipped or unavailable.
- Keep limitations and external dependencies visible in documentation.
- Validate outputs with evidence, not merely successful process exit codes.
- Keep runtime versions explicit and verify imported skill examples against the installed runtime.

### Important technology decision

The preferred stack is **Sculta → Three.js → Shot Director → GSAP + Three.js → Remotion → MP4**.

Blender and Blender Python are not part of the intended production path.

---

## 2. Current capabilities and verified progress

### P0: CI render-bridge repair — COMPLETE

**Problem:** The render-bridge CI fixture did not copy `render_all.mjs` into the temporary project, causing the validation workflow to fail.

**Change:** Updated `.github/workflows/validate-render-bridge.yml` so the fixture includes the required runtime render script.

**Verification:**
- Commit: `b9b8f7cf4653a505fcade21d08ec83744024472a`
- CI run: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52497657727
- Result: successful.

### P1.1: Three.js runtime compatibility policy — COMPLETE

**Problem:** Some imported skills target newer Three.js / React Three Fiber versions than the repo runtime.

**Decision:** Keep the runtime on the existing pinned baseline rather than upgrade blindly. Agents must check compatibility against the installed runtime and adapt examples when needed.

**Runtime baseline recorded:**
- Three.js: `0.171.0` (r171)
- `@types/three`: `0.171.0`
- React Three Fiber: `9.1.2`
- React / React DOM: `19.0.0`
- Remotion: `4.0.552`

**Changes:** Added `docs/threejs-version-compatibility.md` and updated relevant instructions, skill documentation, render-bridge documentation, and CI triggers.

**Verification:**
- Commit: `7c85a8e985d712035436055ca76a6cd7ed726953`
- CI run: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52498497987
- Result: successful.

### P1.2: Real rigged-character asset-to-render test — COMPLETE

**Goal:** Prove that an animated, rigged GLB can travel through the Three.js and Remotion runtime. A static GLB import is not sufficient evidence.

**Implementation:**
- Added:
  - `templates/remotion-three/RiggedCharacterScene.tsx`
  - `templates/remotion-three/RiggedCharacterRoot.tsx`
  - `templates/remotion-three/rigged-character-index.tsx`
  - `docs/character-integration-test.md`
- Test fixture: Khronos glTF Sample Assets Fox GLB, pinned to an immutable source revision and checked by blob hash.
- The test uses `GLTFLoader`, `SkeletonUtils.clone`, `SkinnedMesh`, the `Walk` animation clip, and `AnimationMixer`.
- CI renders a 1280×720, 30fps, 120-frame Remotion composition, checks output metadata and frame differences, creates a contact sheet, and uploads evidence.
- Attribution for the model, rigging, animation, and conversion is documented.

**Verification:**
- CI run: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52499800994
- User reported the run succeeded; all 16 steps passed.
- Contact-sheet review showed the fox and its motion were relatively small/subtle. The test demonstrates technical integration, not production-quality acting or cinematography.

**Explicit boundary:** This test does **not** prove that Sculta can create rigs, skin characters, or generate skeletal animation. It also does not prove arbitrary GLB compatibility, strong character identity continuity, foot contact, deformation quality, or cinematic quality.

### P1.3: Project-generator configuration correctness — COMPLETE

**Changes:**
- Removed `--width` and `--height` options because the renderer supports fixed preset dimensions rather than arbitrary custom dimensions.
- Added fixed format dimensions:
  - `16:9` → 1920×1080
  - `9:16` → 1080×1920
  - `1:1` → 1080×1080
- Project metadata now derives primary width, height, and aspect ratio from the first selected format.
- `--duration` now updates the generated Remotion duration marker, rather than only recording a requested value.
- Updated generator documentation and demo-generation arguments.
- Expanded generator validation to test a 45-second, 60fps project with portrait and square formats.

**CI runs:**
- Generator validation: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52501073545
- Demo validation: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52501173741
- Runtime render: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/actions/runs/52501173632

**Verification:** Project-generator, demo, and runtime-render checks passed in the subsequent P1.4 pull-request validation set. The runtime render covered landscape, portrait, and square outputs, plus the rigged-character composition and output metadata checks.

### Audit remediation phases 0–4 — IMPLEMENTED (local verification; pushed)

These phases close trust and workflow gaps found in the audit. Their commits are pushed to `main`; CI results for these commits are not recorded in this snapshot.

- **Phase 0/1 (`a35055a`): workflow enforcement.**
  - Fixed documentation contradictions and stale content; added `tools/validate_docs.py` and a docs CI workflow.
  - Added production-state schema v2 with approval and evidence fields; extended `tools/production_orchestrator.py` with `start`, `approve`, `complete` and `verify`, including dependency, approval, non-empty-output and checksum enforcement.
  - Added `tools/preflight.py`, stage handoff contracts and orchestrator tests.
- **License (`a465861`):** completed the standard MIT license text; GitHub detects MIT.
- **Phase 2 (`c9c573c`): asset and character boundary.**
  - Asset manifest schema v2 records provenance and capabilities.
  - Sculta is treated as static-geometry only; rigged/skinned/animated Sculta claims are rejected.
  - Rigged characters use a documented external-import route with verified runtime flags and animation-clip checks.
  - Added `tools/test_validate_assets.py`.
- **Phase 3 (`8a3b509`): visual QA release gate.**
  - Visual QA report schema v2 separates `technical`, `automated`, `visual`, `human_review`, `not_run`, `retry_log` and `limitations`.
  - Added `tools/qa_checks.py` for ffprobe metadata, configured-format coverage, sampled blank-frame ratio, referenced asset paths and repeat-render decoded-frame determinism.
  - `tools/validate_visual_qa.py` returns 2 for incomplete evidence and 1 for failures/invalid structure; only fully recorded automated + human review returns 0.
  - `production_orchestrator.py complete qa-delivery` now runs the validator and blocks completion on non-zero exit. Generated state outputs match selected render formats/FPS filenames and include the visual report.
- **Phase 4 (`300f530`): diagnostic evidence.**
  - Added `tools/make_diagnostics.py` to extract full-resolution frames, a tiled contact sheet and a JSON manifest; `--update-report` replaces frame checks with unreviewed entries for the new frames.
  - Runtime-render CI extracts and uploads diagnostic frames and a contact sheet from the rendered demo.
  - Added `tools/test_make_diagnostics.py` and updated QA docs, skill, preflight and CI.

Local verification recorded for Phase 3/4 at implementation time: 10 visual QA tests, 3 diagnostics tests, 5 orchestrator tests and 3 asset tests passed; docs/skills validation and repository preflight passed.

### Config/state truth — COMPLETE (local verification)

- Updated `templates/project.config.example.json` so `output.root/previews/final` match the real `./renders`, `./renders/preview` and `./renders/final` folders, and included the project title field.
- Removed the unused stale `templates/project-template/` duplicate workspace template; `templates/project.config.example.json` and the other canonical templates are the single source.
- `tools/create_project.py` now derives post-production outputs from `video.output_formats`/`video.fps` and derives task approval requirements/status from `workflow.approval_checkpoints` via `apply_config_to_state()`. Disabled checkpoints produce `not_required` approvals with a clear note; non-boolean checkpoint values are rejected.
- Updated `docs/project-structure.md`, `docs/project-generator.md` and `docs/stage-contracts.md` to match the generated layout and config-driven state.
- Added `tools/test_project_config.py` and wired it into the project-generator CI workflow (CI result for that workflow change is not yet observed).
- Local verification on 30 December 2026: `test_project_config.py` (3 tests), `test_production_orchestrator.py` (5), `test_validate_assets.py` (3), `test_visual_qa.py` (10, 4 skipped), `test_make_diagnostics.py` (3 skipped), `validate_docs.py` (0 errors) and `preflight.py --skip-external` (0 errors, 0 warnings) all passed.

---

## 3. Current runtime and repository capabilities

| Area | Current status |
|---|---|
| Project generation | Implemented |
| Production task-graph / readiness validation | Implemented; `complete`/`approve`/`verify` enforce evidence, outputs, approvals and the `qa-delivery` QA gate, but it is not a full execution engine |
| Three.js + Remotion rendering | Working in CI |
| Landscape, portrait, and square formats | Implemented and verified in PR runtime CI |
| 30fps and 60fps output variants | Implemented in runtime workflow |
| Rigged GLB animation render | Demonstrated with a pinned Fox fixture |
| Sculta-generated rigged character | Not supported and explicitly forbidden by the asset contract; rigged assets must use the external import route |
| Asset provenance and rig capability validation | Implemented in asset manifest schema v2; Sculta rig claims rejected |
| GSAP integration | Implemented and CI-verified (PR #2): pinned 3.13.0 with deterministic frame seeking |
| Autonomous Shot Director execution | Not yet proven as an executed stage |
| Prompt-to-video autonomous production | Not yet proven end to end |
| Reproducible npm installation | Implemented and merged; PR CI verified template and generated-project `npm ci` |
| Automated final-render QA | Implemented: `tools/qa_checks.py` records metadata, format coverage, blank-frame ratio, asset-path and repeat-render determinism checks in schema-v2 `visual-report.json` |
| Visual QA release gate | Implemented: `tools/validate_visual_qa.py` distinguishes incomplete vs failed reports; orchestrator blocks `qa-delivery` completion without a passing report; human frame/motion review is still required |
| Diagnostic frames and contact sheet | Implemented: `tools/make_diagnostics.py` extracts frames, tiled contact sheet and manifest; wired into runtime CI |
| Environment preflight (`tools/preflight.py`) | Implemented; reports tool, dependency and skill readiness before production |

### Important implementation detail

`tools/production_orchestrator.py` is currently a **task-graph validator/readiness helper**, not a true autonomous production engine. It does not itself call agents, operate Sculta, animate a scene, or manage the entire production process.

The glowing-orb demo is also not proof of full autonomous workflow execution. `tools/create_demo.py` generates a project and copies hand-authored demo files; it explicitly does not install runtime packages or render a video.

---

## 4. Critique v2: findings and validation

A second review scored the repo **8/10**, up from 7/10. The overall assessment is that the foundation is strong, but the repository still does not prove a dependable prompt-to-video workflow.

| Critique item | Assessment | Notes |
|---|---|---|
| CI proves the stack, not the complete workflow | Valid | Existing demo is hand-authored; no complete agent-driven Sculta-to-shot-to-animation-to-render proof. |
| GSAP is orphaned | Resolved | P1.5 / PR #2 pinned `gsap` 3.13.0 and added a CI-verified, frame-seekable GSAP + Three.js composition. |
| No lockfile | Resolved | P1.4 added a genuine npm lockfile, switched runtime CI to `npm ci`, and verified generated-project lockfile copying and clean installation. |
| Determinism claim is untested | Partly resolved | GSAP CI renders twice and compares sampled frame hashes; `qa_checks.py` compares sampled decoded frames against a supplied repeat render. Broad end-to-end production determinism is still not proven. |
| Character test is weak as a quality test | Mostly valid | It verifies a real rigged GLB animation path, but frame differences do not prove identity continuity or animation quality. The docs do state these limitations. |
| README lacks a permanent watchable artifact | Partly valid | The README contains useful architecture and quick-start information, but a temporary CI artifact is not a durable public showcase. |
| CI trigger coverage has gaps | Valid | Runtime workflow path filters do not cover every relevant skill and documentation area. |
| Skill/runtime version skew | Valid concern | Many imported skill examples target newer Three.js versions than the pinned runtime. |
| Operational gaps | Partly addressed | `tools/preflight.py` now reports environment/dependency readiness; audio/caption pipeline, cost/time model, happy-path manifest and simpler skill loading remain open. |
| Repo hygiene / discoverability | Partly valid | Description, topics, visible demo, and PR gating can be improved; low star count alone is not a technical defect. |

---

## 5. Current blockers and why the repo is not self-sufficient yet

The repo is **not self-sufficient yet**. It is a useful framework with working pieces, not a fully autonomous animation factory.

1. **Reproducible dependencies:** P1.4 is merged. The genuine npm lockfile is committed, the generator copies it, and CI uses `npm ci`.
2. **GSAP:** Resolved in the runtime and CI (pinned 3.13.0 with deterministic frame seeking). Project authors still must actually author and verify GSAP timelines where used.
3. **Autonomous production execution:** The task graph describes/validates stages, but the agent still needs to execute the stages and pass real outputs between them.
4. **Asset pipeline:** Sculta is useful for static geometry/CAD tasks, but the current evidence does not show Sculta producing a rigged, animated character. A documented alternative asset route is required when Sculta cannot perform a stage.
5. **Shot Director:** The repo needs a real handoff from shot/camera planning into scene and animation source, then into rendering.
6. **End-to-end proof:** One creative prompt should produce a complete set of verified outputs without manually filling hidden gaps.
7. **Visual QA and recovery:** Phase 3/4 added automated final-render checks, diagnostic frames/contact sheets, bounded retry logging and an orchestrator release gate. Human visual review remains authoritative; audio QA and automated visual-defect detection are not implemented.
8. **Public showcase:** A permanent, watchable demo should be easy for a new visitor to find.

External requirements remain: an AI coding/production agent, appropriate Sculta integration/runtime where used, Node/npm, Remotion-compatible rendering dependencies, FFmpeg or equivalent media tooling, and any external assets or services the chosen workflow needs.

---

## 6. Remaining roadmap

The roadmap below is a recommended sequence based on the audit. Items are not marked complete until implementation and verification evidence exist.

### P1.4: Reproducible runtime installation — COMPLETE

**Completed:** PR #1 was merged on 29 December 2026.

- Merge commit: `146d382fe5acefe0c175ea461494d4a32e5a6647`
- PR: https://github.com/biggybird/AI-Agent-powered-3D-Animation-Workflow/pull/1
- Added the genuine `templates/runtime/package-lock.json` generated by npm.
- Updated `tools/create_project.py` to copy the lockfile into generated projects.
- Updated runtime-render CI to use `npm ci` and cache against the lockfile.
- All seven PR checks passed, including the multi-format runtime render.
- Bootstrap validation passed clean `npm ci` in both the template and generated project.

### P1.5: Real GSAP integration — COMPLETE (PR #2)

**Goal:** Prove that GSAP is part of the actual animation pipeline, not just named in instructions.

Tasks:
- Add and pin GSAP in runtime dependencies.
- Add a small, deterministic GSAP + Three.js animation example.
- Define lifecycle/cleanup and frame-seeking behavior compatible with Remotion's deterministic rendering.
- Add a CI render that exercises the GSAP timeline.
- Document when to use GSAP versus direct frame-based animation.

Acceptance criteria:
- GSAP is installed from the lockfile.
- A Remotion render visibly uses GSAP-controlled animation.
- Seeking to a frame produces the expected state without relying on uncontrolled wall-clock playback.
- CI verifies the rendered output.

### P1.6: Character Acting & Performance System — PLANNED

**Goal:** Stop characters from defaulting to camera-facing, stiff, presentation-like poses. Make acting, gaze, body mechanics, and interaction explicit production requirements.

Tasks:
- Add per-shot gaze targets and eye/head orientation controls; default gaze should follow story intent, not the camera.
- Define body-facing direction separately from head and eye direction.
- Add blocking and pose beats for discovery, attention shifts, hesitation, reach, contact, reaction, balance, and settling.
- Add anticipation, weight shifts, overlapping action, follow-through, and secondary motion.
- Add camera-aware staging rules: three-quarter views, profiles, over-the-shoulder shots, and motivated camera movement.
- Require character performance notes in the shot plan and validate that animation source implements them.
- Extend visual QA to flag unexplained direct-to-camera gaze, frozen poses, foot sliding, clipping, and repetitive gestures.
- Preserve the 2D-stickman-in-3D-world style; improve rig controls before considering a fully 3D character redesign.

Acceptance criteria:
- A test scene demonstrates a character looking at and interacting with scene targets without defaulting to camera gaze.
- Head, gaze, torso, and limb direction can be controlled independently where the rig supports it.
- A short acting test includes anticipation, a clear action, reaction, and settle.
- QA reports distinguish detectable technical issues from subjective acting-quality judgments.

### P2.1: Autonomous production execution

**Goal:** Move from task-graph validation to real stage execution.

Tasks:
- Define stage input/output contracts and artifact locations.
- Make the agent execute the stages in order.
- Persist stage results, logs, and failure states.
- Pass validated outputs from one stage to the next.
- Prevent later stages from claiming success when an upstream stage failed or was skipped.

Acceptance criteria:
- A production run creates actual artifacts for each completed stage.
- Stage status is evidence-backed.
- Failures are reported clearly and do not silently become success.

### P2.2: Complete asset pipeline

**Goal:** Establish a practical asset creation/import path.

Tasks:
- Define the Sculta handoff for the operations it actually supports.
- Validate exported assets and metadata.
- Clearly distinguish static geometry generation from rigging/skinning/animation.
- Provide a supported external rigged-character import route when Sculta cannot create the required rig.
- Record asset provenance, license, scale, coordinate conventions, and animation clips.

Acceptance criteria:
- At least one asset is created through the documented asset workflow and consumed by the scene.
- The manifest records how the asset was made and what it supports.
- No stage claims Sculta rigging unless it is genuinely demonstrated.

### P2.3: End-to-end prompt-to-video workflow test

**Goal:** Run one creative brief through the complete workflow.

Tasks:
- Feed a single prompt to the agent.
- Produce a script/brief and shot list.
- Create or import assets.
- Build the Three.js scene.
- Produce camera and animation timelines.
- Render 16:9 and 9:16 outputs.
- Record metadata, logs, and QA evidence.

Acceptance criteria:
- Landscape and portrait MP4s are produced.
- The outputs correspond to the same story and preserve character identity.
- The run report identifies automated, manually reviewed, skipped, and unavailable stages.
- Every claimed stage has evidence.

### P2.4: Visual QA and recovery — PARTIALLY COMPLETE

**Implemented in Phase 3/4:** schema-v2 QA report separating technical/automated/visual/human sections; `qa_checks.py` metadata, format, blank-frame ratio, asset-path and repeat-render checks; `make_diagnostics.py` frames/contact sheet/manifest; bounded retry logging; orchestrator release gate; runtime CI diagnostic artifact. Audio QA and automated subjective visual-quality judgment remain out of scope.

**Goal:** Detect bad outputs, not merely successful renders.

Tasks:
- Generate contact sheets and representative frame samples.
- Check black/empty frames, missing assets, clipping, framing, and major continuity failures.
- Add audio/video metadata checks when audio is supported.
- Define retry rules for recoverable failures.
- Keep human review for subjective quality judgments.

Acceptance criteria:
- QA report distinguishes technical checks from visual checks.
- Known failure cases are detected.
- Retries are bounded and logged.
- The system never describes automated checks as proof of artistic quality.

### P2.5: Public demo and documentation

Tasks:
- Produce a durable demo video or GIF and commit or host it in a stable public location.
- Update README with a visible demo, verified quick start, supported features, and limitations.
- Add repository description and relevant topics.
- Broaden CI triggers or add skill/runtime compatibility checks.
- Add a doctor/preflight command for tool and dependency availability.
- Consider a compact skill-loading path to reduce overlap and context overhead.

Acceptance criteria:
- A new visitor can quickly understand and watch what the repo actually produces.
- Quick-start commands are tested.
- External dependencies and limitations are explicit.
- Relevant changes trigger appropriate validation.

---

## 7. Suggested full-workflow test prompt

Use this prompt with the AI agent once the relevant workflow stages are available. It is deliberately designed to expose skipped stages rather than reward a superficial render.

### Test title: The Button Nobody Should Press

Create a 10-second 3D cartoon video about two simple stick-figure characters in a futuristic laboratory. A large red button sits on a pedestal with a clear warning sign. One character points at the warning; the other presses the button. Gravity switches off, loose objects float, and a tiny robot gives a thumbs-up.

Requirements:
1. Follow the repository's documented production workflow from brief to final render.
2. Create or register the characters and required assets. Use Sculta where it is suitable. If a stage requires a capability Sculta does not provide, use a documented alternative and state exactly what was used.
3. Produce a script/brief and a shot list with camera intent.
4. Build the scene in Three.js.
5. Use a real GSAP timeline for the animation if the GSAP integration is available. Do not claim GSAP was used if it was not.
6. Render both 16:9 and 9:16 versions at 30fps.
7. Keep character appearance and identity consistent across shots and aspect ratios.
8. Add sound effects only if the repository has a supported audio workflow. Otherwise list audio as not implemented.
9. Do not silently skip unavailable stages or describe planned work as completed.
10. Produce:
    - creative brief / script
    - shot list and camera plan
    - asset manifest with provenance
    - character definitions
    - scene and animation source
    - landscape and portrait MP4s
    - render metadata and QA report
    - a stage report listing completed, automated, manually reviewed, skipped, and unavailable work

The final report must clearly separate:
- what actually ran,
- what was generated,
- what was checked automatically,
- what still requires human review,
- what could not be completed and why.

---

## 8. Progress snapshot

The project has completed important foundational work:
- Render-bridge CI fixture repaired.
- Three.js runtime compatibility policy documented.
- A real rigged GLB animation path demonstrated through Three.js and Remotion.
- Generator configuration behavior improved for duration and preset formats.
- Documentation consistency fixed and guarded by `tools/validate_docs.py`.
- Production state schema v2, orchestrator `start`/`approve`/`complete`/`verify` enforcement and `tools/preflight.py` added and tested.
- Phase 2 Sculta/rigging boundary enforced: manifest v2 requires provenance and capabilities, validator rejects Sculta rig claims, generic external rigged-character route documented.

The next near-term priorities are:
1. Build P1.6 Character Acting & Performance System to improve gaze, staging, and natural movement.
2. Build stage execution and asset/shot handoffs on top of the enforcement CLI.
3. Prove the complete prompt-to-video workflow with inspectable evidence.
4. Add meaningful visual QA, recovery, and a permanent public demo.

**Overall verdict:** The repository has a credible technical foundation and useful working components. It is not yet self-sufficient. The key transition is from a documented collection of tools and skills to an agent that reliably executes the entire production pipeline and proves the result.
