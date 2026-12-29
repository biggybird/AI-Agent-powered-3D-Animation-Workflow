import type {MotionClip} from "./types";
export const MOTION_LIBRARY:Record<string,MotionClip>={
 idle:{id:"idle",label:"Relaxed idle",durationFrames:48,loop:true,expression:"neutral",tracks:{
 torso:{z:[{frame:0,value:-0.025},{frame:24,value:0.025},{frame:48,value:-0.025}]},
 head:{z:[{frame:0,value:0.015},{frame:24,value:-0.015},{frame:48,value:0.015}]}}},
 walk:{id:"walk",label:"Walk cycle",durationFrames:24,loop:true,expression:"neutral",tracks:{
 root:{y:[{frame:0,value:0},{frame:6,value:0.035},{frame:12,value:0},{frame:18,value:0.035},{frame:24,value:0}]},
 leftUpperArm:{x:[{frame:0,value:-0.42},{frame:12,value:0.42},{frame:24,value:-0.42}]},
 rightUpperArm:{x:[{frame:0,value:0.42},{frame:12,value:-0.42},{frame:24,value:0.42}]},
 leftUpperLeg:{x:[{frame:0,value:0.48},{frame:12,value:-0.48},{frame:24,value:0.48}]},
 rightUpperLeg:{x:[{frame:0,value:-0.48},{frame:12,value:0.48},{frame:24,value:-0.48}]}}},
 run:{id:"run",label:"Run cycle",durationFrames:16,loop:true,expression:"surprised",tracks:{
 root:{y:[{frame:0,value:0.08},{frame:4,value:0.22},{frame:8,value:0.08},{frame:12,value:0.22},{frame:16,value:0.08}]},
 torso:{z:[{frame:0,value:-0.18},{frame:8,value:-0.12},{frame:16,value:-0.18}]},
 leftUpperArm:{x:[{frame:0,value:-0.9},{frame:8,value:0.9},{frame:16,value:-0.9}]},
 rightUpperArm:{x:[{frame:0,value:0.9},{frame:8,value:-0.9},{frame:16,value:0.9}]},
 leftUpperLeg:{x:[{frame:0,value:0.85},{frame:8,value:-0.85},{frame:16,value:0.85}]},
 rightUpperLeg:{x:[{frame:0,value:-0.85},{frame:8,value:0.85},{frame:16,value:-0.85}]}}},
 wave:{id:"wave",label:"Friendly wave",durationFrames:36,loop:false,expression:"happy",tracks:{
 rightUpperArm:{z:[{frame:0,value:-0.1},{frame:8,value:-2.1},{frame:18,value:-1.85},{frame:28,value:-2.1},{frame:36,value:-0.1}]},
 rightLowerArm:{x:[{frame:0,value:0},{frame:8,value:-1.1},{frame:18,value:-0.55},{frame:28,value:-1.1},{frame:36,value:0}]},
 head:{z:[{frame:0,value:0},{frame:12,value:0.12},{frame:36,value:0}]}}},
 point:{id:"point",label:"Pointing gesture",durationFrames:30,loop:false,expression:"neutral",tracks:{
 rightUpperArm:{z:[{frame:0,value:-0.1},{frame:10,value:-1.35},{frame:30,value:-1.35}]},
 rightLowerArm:{x:[{frame:0,value:0},{frame:10,value:-0.15},{frame:30,value:-0.15}]},
 head:{y:[{frame:0,value:0},{frame:10,value:0.22},{frame:30,value:0.22}]}}},
 react:{id:"react",label:"Surprised reaction",durationFrames:24,loop:false,expression:"surprised",tracks:{
 root:{y:[{frame:0,value:0},{frame:5,value:0.18},{frame:12,value:0.08},{frame:24,value:0}]},
 torso:{x:[{frame:0,value:0},{frame:5,value:-0.28},{frame:24,value:0}]},
 leftUpperArm:{z:[{frame:0,value:0.1},{frame:5,value:0.85},{frame:24,value:0.25}]},
 rightUpperArm:{z:[{frame:0,value:-0.1},{frame:5,value:-0.85},{frame:24,value:-0.25}]}}}
};
