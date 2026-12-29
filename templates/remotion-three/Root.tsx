import React from "react";
import {Composition} from "remotion";
import {ThreeScene} from "./ThreeScene";

export const RemotionRoot: React.FC = () => (
  <Composition id="ThreeDScene" component={ThreeScene} durationInFrames={300} fps={30} width={1920} height={1080} />
);
