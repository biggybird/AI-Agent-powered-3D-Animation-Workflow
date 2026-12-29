# Tool Discovery and Selection

Tools listed here are candidates, not mandatory dependencies.

| Capability | Candidate tools | Verification |
|---|---|---|
| Procedural 3D scenes | Three.js or another 3D engine | Build and render a minimal scene |
| Timeline composition | Remotion or another compositor | Render a short test composition |
| 3D asset generation | Sculta or installed modeling tools | Create and export a test asset |
| Media processing | FFmpeg or equivalent | Probe a sample and encode a short clip |
| Audio processing | Installed audio tools | Load and export a test clip |
| Final rendering | Browser/WebGL or installed renderer | Produce and inspect a preview |

Inspect installed commands, versions, packages, browser support, GPU/CPU limits, and storage. Record results in production/tool-inventory.md.

Prefer tools already available. Select by required capability, output format, licensing, portability, and resource cost. Test unfamiliar alternatives on a small task. Ask before installing impactful dependencies or downloading large assets.

A fallback must preserve required output properties. A compositor is not automatically a substitute for a modeler. Disclose trade-offs when quality, editability, timing, or format changes.
