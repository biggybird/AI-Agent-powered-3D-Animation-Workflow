import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { interpolate, useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { useLoader } from "@react-three/fiber";

const ImportedAsset: React.FC<{src: string; position?: [number, number, number]; scale?: number}> = ({src, position = [0, 0, 0], scale = 1}) => {
  const gltf = useLoader(GLTFLoader, staticFile(src));
  return <primitive object={gltf.scene} position={position} scale={scale} />;
};

export const ThreeScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const seconds = frame / fps;
  const travelX = interpolate(frame, [0, 180], [-2.5, 2.5], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  const bobY = Math.sin(seconds * 2) * 0.18;
  const spin = seconds * 0.7;

  return (
    <ThreeCanvas width={width} height={height} camera={{position: [0, 1.5, 8], fov: 42}} style={{backgroundColor: "#10131d"}}>
      <ambientLight intensity={0.7} />
      <directionalLight position={[4, 7, 5]} intensity={2} castShadow />
      <mesh position={[travelX, bobY, 0]} rotation={[spin * 0.35, spin, spin * 0.12]} castShadow>
        <icosahedronGeometry args={[0.85, 1]} />
        <meshStandardMaterial color="#68d9c2" roughness={0.42} metalness={0.12} />
      </mesh>
      <mesh position={[0, -1.15, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[30, 30]} />
        <meshStandardMaterial color="#242b3b" roughness={0.9} />
      </mesh>
      {/* Uncomment after copying a validated GLB into public/assets. */}
      {/* <ImportedAsset src="assets/hero-prop/model.glb" position={[0, 0, 0]} /> */}
    </ThreeCanvas>
  );
};

export {ImportedAsset};
