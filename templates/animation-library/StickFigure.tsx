import React from "react";
import type {ThreeElements} from "@react-three/fiber";
import type {Expression,JointPose} from "./types";
type Props=ThreeElements["group"]&{pose?:JointPose;expression?:Expression;color?:string;lineRadius?:number};
const Limb:React.FC<{length:number;radius:number;color:string}>=({length,radius,color})=><mesh position={[0,-length/2,0]}><cylinderGeometry args={[radius,radius,length,8]}/><meshStandardMaterial color={color}/></mesh>;
const Joint:React.FC<{position:[number,number,number];rotation?:readonly [number,number,number];length:number;radius:number;color:string;children?:React.ReactNode}>=({position,rotation=[0,0,0],length,radius,color,children})=><group position={position} rotation={[rotation[0],rotation[1],rotation[2]]}><Limb length={length} radius={radius} color={color}/>{children}</group>;
export const StickFigure:React.FC<Props>=({pose={},expression="neutral",color="#f2f2f2",lineRadius=0.045,...groupProps})=>{
 const r=(name:keyof JointPose)=>pose[name]??[0,0,0];const torso=r("torso"),head=r("head");\n const mouthScale:readonly [number,number,number]=expression==="happy"?[1.6,0.45,0.55]:expression==="surprised"?[0.65,1.8,0.65]:expression==="sad"?[1.25,0.7,0.55]:expression==="angry"?[1.1,0.55,0.55]:[1,0.35,0.5];\n const browTilt=expression==="angry"?0.28:expression==="sad"?-0.18:0;
 return <group {...groupProps} position={pose.root?[pose.root[0],pose.root[1],pose.root[2]]:groupProps.position} rotation={[torso[0],torso[1],torso[2]]}>
  <Joint position={[0,1.15,0]} rotation={head} length={0.36} radius={lineRadius*3.2} color={color}/>
  <mesh position={[0,1.62,0]}><sphereGeometry args={[0.22,12,10]}/><meshStandardMaterial color={color}/></mesh>
  <Joint position={[0,0.35,0]} length={0.9} radius={lineRadius} color={color}/>
  <Joint position={[-0.38,0.78,0]} rotation={r("leftUpperArm")} length={0.48} radius={lineRadius} color={color}><Joint position={[0,-0.48,0]} rotation={r("leftLowerArm")} length={0.42} radius={lineRadius*0.9} color={color}/></Joint>
  <Joint position={[0.38,0.78,0]} rotation={r("rightUpperArm")} length={0.48} radius={lineRadius} color={color}><Joint position={[0,-0.48,0]} rotation={r("rightLowerArm")} length={0.42} radius={lineRadius*0.9} color={color}/></Joint>
  <Joint position={[-0.19,-0.12,0]} rotation={r("leftUpperLeg")} length={0.62} radius={lineRadius*1.15} color={color}><Joint position={[0,-0.62,0]} rotation={r("leftLowerLeg")} length={0.58} radius={lineRadius} color={color}/></Joint>
  <Joint position={[0.19,-0.12,0]} rotation={r("rightUpperLeg")} length={0.62} radius={lineRadius*1.15} color={color}><Joint position={[0,-0.62,0]} rotation={r("rightLowerLeg")} length={0.58} radius={lineRadius} color={color}/></Joint>
 </group>;
};
