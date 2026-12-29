#!/usr/bin/env python3
"""Static contract checks for the frame-sampled animation library."""
from __future__ import annotations
import argparse
from pathlib import Path
REQUIRED={"types.ts":["JointName","JointPose","MotionClip","Expression"],"sampler.ts":["sampleClip","blendPoses","sampleTransition","absoluteFrame","durationFrames"],"clips.ts":['id:"idle"','id:"walk"','id:"run"','id:"wave"','id:"point"','id:"react"'],"StickFigure.tsx":["export const StickFigure","leftUpperArm","rightUpperLeg","cylinderGeometry","expression","mouthScale"],"index.ts":["./types","./clips","./sampler","./StickFigure","./camera"],"camera.ts":["sampleCameraMove","CAMERA_MOVES","pushIn","panLeft","craneUp"]}
FORBIDDEN=["Date.now(","performance.now(","Math.random(","requestAnimationFrame(","setInterval("]
def main()->int:
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("project",type=Path,nargs="?",default=Path("."));root=p.parse_args().project/"src"/"animation";errors=[]
 for name,tokens in REQUIRED.items():
  path=root/name
  if not path.is_file():errors.append(f"missing animation library file: {path}");continue
  content=path.read_text(encoding="utf-8")
  for token in tokens:
   if token not in content:errors.append(f"{path}: missing token {token!r}")
  for token in FORBIDDEN:
   if token in content:errors.append(f"{path}: forbidden API {token!r}")
 if errors:
  print("Animation library validation FAILED:")
  for error in errors:print(f"- {error}")
  return 1
 print("Animation library static contract PASSED. Runtime motion and visual quality are not tested.")
 return 0
if __name__=="__main__":raise SystemExit(main())
