import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";

const DURATIONS = {30: 300, 60: 600} as const;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1080} height={1080} />
    <Composition id="ThreeDScene-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1080} height={1080} />
  </>
);
