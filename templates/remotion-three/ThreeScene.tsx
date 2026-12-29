import React from "react";
import {ThreeCanvas} from "@remotion/three";
import {useCurrentFrame, useVideoConfig, staticFile} from "remotion";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {useLoader} from "@react-three/fiber";
import {MOTION_LIBRARY, sampleClip, StickFigure} from "../animation";

const ImportedAsset: React.FC<{src: string}> = ({src}) => {
  const gltf = useLoader(GLTFLoader, staticFile(src));
  return <primitive object={gltf.scene} />;
};

export const ThreeScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const aspectRatio = width / height;
  // Recompose horizontally separated subjects for narrow formats without stretching geometry.
  const horizontalLayoutScale = Math.min(1, aspectRatio / (16 / 9));
  const seconds = frame / fps;
  // Keep story beats at the same real-time timestamps at 30 and 60 FPS.
  const timelineFrame = (frame * 30) / fps;
  let motion;
  let heroX: number;

  if (timelineFrame < 45) {
    motion = sampleClip(MOTION_LIBRARY.idle, timelineFrame, 30);
    heroX = -2.25;
  } else if (timelineFrame < 135) {
    motion = sampleClip(MOTION_LIBRARY.walk, timelineFrame - 45, 30);
    heroX = -2.25 + Math.min(1, (timelineFrame - 45) / 90) * 2.75;
  } else if (timelineFrame < 165) {
    motion = sampleClip(MOTION_LIBRARY.react, timelineFrame - 135, 30);
    heroX = 0.5;
  } else if (timelineFrame < 210) {
    motion = sampleClip(MOTION_LIBRARY.point, timelineFrame - 165, 30);
    heroX = 0.5;
  } else if (timelineFrame < 270) {
    motion = sampleClip(MOTION_LIBRARY.wave, timelineFrame - 210, 30);
    heroX = 0.5;
  } else {
    motion = sampleClip(MOTION_LIBRARY.idle, timelineFrame - 270, 30);
    heroX = 0.5;
  }

  const pose = {
    ...motion.pose,
    root: [heroX * horizontalLayoutScale, motion.pose.root?.[1] ?? 0, 0] as const,
  };
  const orbX = 2.2 * horizontalLayoutScale;
  const pulse = 1 + Math.sin(seconds * Math.PI * 2) * 0.08;

  return (
    <ThreeCanvas width={width} height={height} camera={{position: [0, 1.1, 10], fov: 38}} style={{backgroundColor: "#101827"}}>
      <ambientLight intensity={0.65} />
      <directionalLight position={[-4, 7, 5]} intensity={1.6} />
      <pointLight position={[orbX, 1.4, 1.5]} intensity={2.5} color="#65e6ff" distance={8} />
      <mesh position={[0, -1.45, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[30, 30]} />
        <meshStandardMaterial color="#26364a" roughness={0.92} />
      </mesh>
      <mesh position={[orbX, -1.12, 0]}>
        <cylinderGeometry args={[0.72, 0.9, 0.55, 32]} />
        <meshStandardMaterial color="#41536b" metalness={0.45} roughness={0.48} />
      </mesh>
      <mesh position={[orbX, 0.05, 0]} scale={pulse}>
        <icosahedronGeometry args={[0.72, 2]} />
        <meshStandardMaterial color="#72eaff" emissive="#159fc4" emissiveIntensity={1.8} roughness={0.22} metalness={0.15} />
      </mesh>
      <StickFigure pose={pose} expression={motion.expression} color="#f4f7ff" lineRadius={0.055} scale={0.92} />
    </ThreeCanvas>
  );
};
