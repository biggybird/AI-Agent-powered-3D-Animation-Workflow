export type CameraKey={frame:number;position:[number,number,number];target:[number,number,number];fov:number};
export type CameraMove={id:string;durationFrames:number;loop:boolean;keys:CameraKey[]};
export type CameraPose={position:[number,number,number];target:[number,number,number];fov:number};
const clamp=(v:number,a:number,b:number)=>Math.max(a,Math.min(b,v));
const smooth=(t:number)=>t*t*(3-2*t);
function mix(a:number,b:number,t:number){return a+(b-a)*t;}
export function sampleCameraMove(move:CameraMove,absoluteFrame:number):CameraPose{
 if(!Number.isFinite(absoluteFrame)||move.durationFrames<=0||move.keys.length<2)throw new Error("Camera move needs a positive duration and at least two keys");
 const f=move.loop?Math.max(0,absoluteFrame)%move.durationFrames:clamp(absoluteFrame,0,move.durationFrames);
 let a=move.keys[0],b=move.keys[move.keys.length-1];
 for(let i=0;i<move.keys.length-1;i++){if(f>=move.keys[i].frame&&f<=move.keys[i+1].frame){a=move.keys[i];b=move.keys[i+1];break;}}
 const t=smooth(b.frame===a.frame?0:(f-a.frame)/(b.frame-a.frame));
 return {position:[mix(a.position[0],b.position[0],t),mix(a.position[1],b.position[1],t),mix(a.position[2],b.position[2],t)],target:[mix(a.target[0],b.target[0],t),mix(a.target[1],b.target[1],t),mix(a.target[2],b.target[2],t)],fov:mix(a.fov,b.fov,t)};
}
export const CAMERA_MOVES:Record<string,CameraMove>={
 pushIn:{id:"pushIn",durationFrames:60,loop:false,keys:[{frame:0,position:[0,2.4,9],target:[0,1,0],fov:42},{frame:60,position:[0,1.8,5.5],target:[0,1,0],fov:38}]},
 panLeft:{id:"panLeft",durationFrames:48,loop:false,keys:[{frame:0,position:[4,2,8],target:[0,1,0],fov:42},{frame:48,position:[-4,2,8],target:[0,1,0],fov:42}]},
 craneUp:{id:"craneUp",durationFrames:48,loop:false,keys:[{frame:0,position:[0,1,8],target:[0,1,0],fov:42},{frame:48,position:[0,5,8],target:[0,1,0],fov:42}]}
};
