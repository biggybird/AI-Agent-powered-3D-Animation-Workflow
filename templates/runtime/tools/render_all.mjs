#!/usr/bin/env node
/**
 * Render aspect-ratio variants from the same Remotion scene.
 * Usage: npm run render:all -- 16:9,9:16
 * Supported formats: 16:9, 9:16, 1:1. Defaults to landscape + portrait.
 */
import {spawnSync} from "node:child_process";
import {mkdirSync, readFileSync} from "node:fs";
import {dirname, resolve} from "node:path";

const PRESETS = {
  "16:9": {composition: "ThreeDScene", filename: "final-16x9.mp4"},
  "9:16": {composition: "ThreeDScene-9x16", filename: "final-9x16.mp4"},
  "1:1": {composition: "ThreeDScene-1x1", filename: "final-1x1.mp4"},
};
const projectConfig = JSON.parse(readFileSync("project.config.json", "utf8"));
const configuredFormats = projectConfig.video?.output_formats?.join(",") || "16:9,9:16";
const requested = (process.argv[2] ?? configuredFormats).split(",").map((value) => value.trim()).filter(Boolean);
if (requested.length === 0 || new Set(requested).size !== requested.length) {
  console.error("Pass one or more unique formats: 16:9,9:16,1:1");
  process.exit(2);
}
const unsupported = requested.filter((format) => !PRESETS[format]);
if (unsupported.length > 0) {
  console.error(`Unsupported format(s): ${unsupported.join(", ")}. Supported: 16:9, 9:16, 1:1.`);
  process.exit(2);
}
const npx = process.platform === "win32" ? "npx.cmd" : "npx";
for (const format of requested) {
  const preset = PRESETS[format];
  const output = resolve("renders/final", preset.filename);
  mkdirSync(dirname(output), {recursive: true});
  console.log(`\nRendering ${format} -> ${output}`);
  const result = spawnSync(npx, [
    "remotion", "render", "src/remotion/index.tsx", preset.composition,
    output, "--codec=h264", "--concurrency=1",
  ], {stdio: "inherit"});
  if (result.error) {
    console.error(result.error.message);
    process.exit(1);
  }
  if (result.status !== 0) process.exit(result.status ?? 1);
}
console.log(`\nSuccessfully rendered ${requested.join(" + ")}.`);
