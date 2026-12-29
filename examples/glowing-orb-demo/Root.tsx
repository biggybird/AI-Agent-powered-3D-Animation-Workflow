import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";
import {GsapTimelineScene} from "./GsapTimelineScene";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="GsapTimelineIntegrationTest" component={GsapTimelineScene} durationInFrames={120} fps={30} width={1280} height={720} />
    <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={300} fps={30} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16" component={ThreeScene} durationInFrames={300} fps={30} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1" component={ThreeScene} durationInFrames={300} fps={30} width={1080} height={1080} />
    <Composition id="ThreeDScene-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1920} height={1080} />
    <Composition id="ThreeDScene-9x16-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1080} height={1920} />
    <Composition id="ThreeDScene-1x1-60fps" component={ThreeScene} durationInFrames={600} fps={60} width={1080} height={1080} />
    <Composition id="GlowingOrbDemo" component={ThreeScene} durationInFrames={300} fps={30} width={1920} height={1080} />
  </>
);
