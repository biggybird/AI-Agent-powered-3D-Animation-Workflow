import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";
import {GsapTimelineScene} from "./GsapTimelineScene";

export const DURATION_SECONDS = 10;
const DURATIONS = {30: DURATION_SECONDS * 30, 60: DURATION_SECONDS * 60} as const;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="GsapTimelineIntegrationTest" component={GsapTimelineScene} durationInFrames={120} fps={30} width={1280} height={720} />
    <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1" component={ThreeScene} durationInFrames={DURATIONS[30]} fps={30} width={1080} height={1080} />
    <Composition id="ThreeDScene-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1-60fps" component={ThreeScene} durationInFrames={DURATIONS[60]} fps={60} width={1080} height={1080} />
  </>
);
