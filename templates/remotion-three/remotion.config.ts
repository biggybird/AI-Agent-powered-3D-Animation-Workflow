import {Config} from "@remotion/cli/config";

// Remotion 4.x local WebGL rendering recommendation.
// Direct Node rendering APIs need chromiumOptions.gl = "angle" in their options.
Config.setChromiumOpenGlRenderer("angle");
