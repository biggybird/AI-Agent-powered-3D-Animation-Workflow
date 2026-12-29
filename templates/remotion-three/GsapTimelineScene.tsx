import React, {useEffect, useMemo} from "react";
import {gsap} from "gsap";
import {ThreeCanvas} from "@remotion/three";
import {useCurrentFrame, useVideoConfig} from "remotion";

/**
 * A paused GSAP timeline is sampled at an absolute Remotion frame.
 * No GSAP ticker playback or wall-clock delta is used for rendering.
 */
export const GsapTimelineScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();

  const animated = useMemo(() => ({x: -2.5, rotation: 0, scale: 0.7}), []);
  const timeline = useMemo(
    () =>
      gsap
        .timeline({paused: true})
        .to(animated, {
          x: 2.5,
          rotation: Math.PI * 2,
          scale: 1.25,
          duration: 4,
          ease: "power2.inOut",
        }),
    [animated],
  );

  const progress = Math.max(0, Math.min(1, frame / (fps * 4)));
  timeline.totalProgress(progress, false);

  useEffect(() => {
    return () => {
      timeline.kill();
    };
  }, [timeline]);

  return (
    <ThreeCanvas
      width={width}
      height={height}
      camera={{position: [0, 0, 9], fov: 42}}
      style={{backgroundColor: "#101827"}}
    >
      <ambientLight intensity={0.8} />
      <directionalLight position={[-4, 6, 5]} intensity={1.4} />
      <mesh position={[animated.x, 0, 0]} rotation={[0, animated.rotation, 0]} scale={animated.scale}>
        <icosahedronGeometry args={[1, 2]} />
        <meshStandardMaterial color="#72eaff" emissive="#159fc4" emissiveIntensity={0.8} metalness={0.25} roughness={0.3} />
      </mesh>
      <mesh position={[0, -1.7, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[12, 12]} />
        <meshStandardMaterial color="#26364a" roughness={0.95} />
      </mesh>
    </ThreeCanvas>
  );
};
