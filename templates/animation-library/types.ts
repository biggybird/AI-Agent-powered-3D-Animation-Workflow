export type JointName = "root"|"torso"|"head"|"leftUpperArm"|"leftLowerArm"|"rightUpperArm"|"rightLowerArm"|"leftUpperLeg"|"leftLowerLeg"|"rightUpperLeg"|"rightLowerLeg";
export type JointPose = Partial<Record<JointName, readonly [number,number,number]>>;
export type Expression = "neutral"|"happy"|"surprised"|"sad"|"angry";
export type MotionKey = {frame:number;value:number};
export type JointTrack = {x?:MotionKey[];y?:MotionKey[];z?:MotionKey[]};
export type MotionClip = {id:string;label:string;durationFrames:number;loop:boolean;expression:Expression;tracks:Partial<Record<JointName,JointTrack>>};
export type SampledMotion = {pose:JointPose;expression:Expression;localFrame:number};
