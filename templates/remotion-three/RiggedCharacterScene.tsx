import React, {useMemo} from "react";
import * as THREE from "three";
import {ThreeCanvas} from "@remotion/three";
import {useCurrentFrame, useVideoConfig, staticFile} from "remotion";
import {useLoader} from "@react-three/fiber";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {clone} from "three/addons/utils/SkeletonUtils.js";

export const RiggedCharacterScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const gltf = useLoader(GLTFLoader, staticFile("assets/fox/Fox.glb"));

  const character = useMemo(() => {
    const instance = clone(gltf.scene);
    instance.scale.setScalar(0.01);
    instance.updateMatrixWorld(true);
    const bounds = new THREE.Box3().setFromObject(instance);
    const center = bounds.getCenter(new THREE.Vector3());
    instance.position.set(-center.x, -bounds.min.y, -center.z);
    instance.updateMatrixWorld(true);
    return instance;
  }, [gltf]);

  const walkClip = gltf.animations.find((clip) => clip.name === "Walk");
  if (!walkClip) {
    throw new Error(`Rigged character fixture is missing the expected "Walk" animation. Found: ${gltf.animations.map((clip) => clip.name).join(", ")}`);
  }

  const hasSkinnedMesh = useMemo(() => {
    let found = false;
    character.traverse((object) => {
      if ((object as THREE.SkinnedMesh).isSkinnedMesh) found = true;
    });
    return found;
  }, [character]);

  if (!hasSkinnedMesh) {
    throw new Error("Rigged character fixture loaded, but contains no SkinnedMesh.");
  }

  const mixer = useMemo(() => {
    const animationMixer = new THREE.AnimationMixer(character);
    animationMixer.clipAction(walkClip).play();
    return animationMixer;
  }, [character, walkClip]);

  // Absolute-time seeking keeps the same composition frame deterministic,
  // including when Remotion renders frames out of order.
  mixer.setTime(frame / fps);

  return (
    <ThreeCanvas
      width={width}
      height={height}
      camera={{position: [0, 1.05, 3.4], fov: 38}}
      style={{backgroundColor: "#101827"}}
    >
      <ambientLight intensity={0.8} />
      <directionalLight position={[-3, 6, 4]} intensity={2.1} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.015, 0]}>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial color="#26364a" roughness={0.95} />
      </mesh>
      <primitive object={character} />
    </ThreeCanvas>
  );
};
