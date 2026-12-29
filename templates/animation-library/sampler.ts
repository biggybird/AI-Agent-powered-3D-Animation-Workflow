import type {JointName,JointPose,JointTrack,MotionClip,MotionKey,SampledMotion} from "./types";
const JOINTS:JointName[]=["root","torso","head","leftUpperArm","leftLowerArm","rightUpperArm","rightLowerArm","leftUpperLeg","leftLowerLeg","rightUpperLeg","rightLowerLeg"];
const clamp=(v:number,lo:number,hi:number)=>Math.max(lo,Math.min(hi,v));
function sampleTrack(keys:MotionKey[]|undefined,frame:number):number{
 if(!keys?.length)return 0;if(frame<=keys[0].frame)return keys[0].value;
 const last=keys[keys.length-1];if(frame>=last.frame)return last.value;
 for(let i=0;i<keys.length-1;i++){const a=keys[i],b=keys[i+1];if(frame>=a.frame&&frame<=b.frame){const t=(frame-a.frame)/(b.frame-a.frame),e=t*t*(3-2*t);return a.value+(b.value-a.value)*e;}}
 return last.value;
}
export function sampleClip(clip:MotionClip,absoluteFrame:number,fps:number):SampledMotion{
 if(!Number.isFinite(absoluteFrame)||!Number.isFinite(fps)||fps<=0||clip.durationFrames<=0)throw new Error("absoluteFrame must be finite, fps and clip duration must be positive");
 const raw=Math.max(0,absoluteFrame),localFrame=clip.loop?raw%clip.durationFrames:clamp(raw,0,clip.durationFrames);
 const pose:Record<string,readonly [number,number,number]>={};
 for(const joint of JOINTS){const track:JointTrack|undefined=clip.tracks[joint];if(track)pose[joint]=[sampleTrack(track.x,localFrame),sampleTrack(track.y,localFrame),sampleTrack(track.z,localFrame)];}
 return {pose:pose as JointPose,expression:clip.expression,localFrame};
}
export function blendPoses(a:JointPose,b:JointPose,amount:number):JointPose{
 const t=clamp(amount,0,1),out:Record<string,readonly [number,number,number]>={};
 for(const joint of JOINTS){const av=a[joint]??[0,0,0],bv=b[joint]??[0,0,0];out[joint]=[av[0]+(bv[0]-av[0])*t,av[1]+(bv[1]-av[1])*t,av[2]+(bv[2]-av[2])*t];}
 return out as JointPose;
}
export function sampleTransition(from:MotionClip,to:MotionClip,absoluteFrame:number,fps:number,transitionFrames:number,startFrame=0):SampledMotion{
 const elapsed=Math.max(0,absoluteFrame-startFrame),a=sampleClip(from,absoluteFrame,fps),b=sampleClip(to,elapsed,fps),t=transitionFrames<=0?1:clamp(elapsed/transitionFrames,0,1);
 return {pose:blendPoses(a.pose,b.pose,t),expression:t<0.5?a.expression:b.expression,localFrame:b.localFrame};
}
