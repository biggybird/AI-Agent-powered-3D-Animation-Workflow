import React from "react";
import {Composition} from "remotion";
import {RiggedCharacterScene} from "./RiggedCharacterScene";

export const RiggedCharacterRoot: React.FC = () => (
  <Composition
    id="RiggedCharacterIntegrationTest"
    component={RiggedCharacterScene}
    durationInFrames={120}
    fps={30}
    width={1280}
    height={720}
  />
);
