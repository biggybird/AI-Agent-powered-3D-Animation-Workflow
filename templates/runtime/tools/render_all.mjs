#!/usr/bin/env node
/** Render aspect-ratio and frame-rate variants from the same Remotion scene.
 * Usage: npm run render:all -- 16:9,9:16 --fps=30,60
 */
import {spawnSync} from "node:child_process";
import {mkdirSync, readFileSync} from "node:fs";
import {dirname, resolve} from "node:path";

const PRESETS = {
  "16:9": {composition30: "ThreeDScene", composition60: "ThreeDScene-60fps", filename30: "final-16x9.mp4", filename60: "final-16x9-60fps.mp4"},
  "9:16": {composition30: "ThreeDScene-9x16", composition60: "ThreeDScene-9x16-60fps", filename30: "final-9x16.mp4", filename60: "final-9x16-60fps.mp4"},
  "1:1": {composition30: "ThreeDScene-1x1", composition60: "ThreeDScene-1x1-60fps", filename30: "final-1x1.mp4", filename60: "final-1x1-60fps.mp4"},
};
const config = JSON.parse(readFileSync("project.config.json", "utf8"));
const configuredFormats = config.video?.output_formats?.join(",") || "16:9,9:16";
const requestedFormats = (process.argv[2] ?? configuredFormats).split(",").map((v) => v.trim()).filter(Boolean);
const fpsArg = process.argv.slice(3).find((v) => v.startsWith("--fps="))?.slice(6);
const requestedFps = (fpsArg ?? String(config.video?.fps ?? 30)).split(",").map((v) => Number(v.trim()));
if (!requestedFormats.length || new Set(requestedFormats).size !== requestedFormats.length) {
  console.error("Pass unique formats: 16:9,9:16,1:1"); process.exit(2);
}
if (!requestedFps.length || requestedFps.some((fps) => ![30, 60].includes(fps)) || new Set(requestedFps).size !== requestedFps.length) {
  console.error("FPS must be 30, 60, or a comma-separated combination: --fps=30,60"); process.exit(2);
}
const unsupported = requestedFormats.filter((format) => !PRESETS[format]);
if (unsupported.length) { console.error(`Unsupported format(s): ${unsupported.join(", ")}`); process.exit(2); }
const npx = process.platform === "win32" ? "npx.cmd" : "npx";
for (const fps of requestedFps) {
  for (const format of requestedFormats) {
    const preset = PRESETS[format];
    const composition = fps === 30 ? preset.composition30 : preset.composition60;
    const filename = fps === 30 ? preset.filename30 : preset.filename60;
    const output = resolve("renders/final", filename);
    mkdirSync(dirname(output), {recursive: true});
    console.log(`\\nRendering ${format} at ${fps} FPS -> ${output}`);
    const result = spawnSync(npx, ["remotion", "render", "src/remotion/index.tsx", composition, output, "--codec=h264", "--concurrency=1"], {stdio:"inherit"});
    if (result.error) { console.error(result.error.message); process.exit(1); }
    if (result.status !== 0) process.exit(result.status ?? 1);
  }
}
console.log(`\\nSuccessfully rendered ${requestedFormats.join(" + ")} at ${requestedFps.join(" + ")} FPS.`);
