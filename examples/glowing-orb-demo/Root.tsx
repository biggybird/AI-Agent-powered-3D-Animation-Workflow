import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={300} fps={30} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16" component={ThreeScene} durationInFrames={300} fps={30} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1" component={ThreeScene} durationInFrames={300} fps={30} width={1080} height={1080} />
    <Composition id="ThreeDScene-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1080} height={1080} />
    <Composition id="GlowingOrbDemo" component={ThreeScene} durationInFrames={300} fps={30} width={1920} height={1080} />
  </>
);
