import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";

const FPS = 30;
const DURATION_IN_FRAMES = 300;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={DURATION_IN_FRAMES} fps={FPS} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16" component={ThreeScene} durationInFrames={DURATION_IN_FRAMES} fps={FPS} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1" component={ThreeScene} durationInFrames={DURATION_IN_FRAMES} fps={FPS} width={1080} height={1080} />
    <Composition id="GlowingOrbDemo" component={ThreeScene} durationInFrames={DURATION_IN_FRAMES} fps={FPS} width={1920} height={1080} />
  </>
);
