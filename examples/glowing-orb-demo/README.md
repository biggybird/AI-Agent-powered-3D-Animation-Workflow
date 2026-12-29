# The Glowing Orb

A 10-second, 16:9 stick-figure-in-a-3D-world demonstration.

## Story

A curious stick-figure character notices a mysterious glowing orb, walks toward it, reacts with surprise, points at it, then waves to the viewer.

## Shot beats

| Frames | Time | Beat | Character action |
|---|---:|---|---|
| 0-44 | 0.0-1.5s | Establish | Idle, notices the orb |
| 45-134 | 1.5-4.5s | Approach | Walks toward the pedestal |
| 135-164 | 4.5-5.5s | Discovery | Surprised reaction |
| 165-209 | 5.5-7.0s | Reveal | Points at the orb |
| 210-269 | 7.0-9.0s | Button | Waves to the viewer |
| 270-299 | 9.0-10.0s | Hold | Returns to idle |

## What this demonstrates

- Procedural stick-figure character from the reusable animation library.
- Frame-sampled idle, walk, react, point and wave clips.
- Three.js environment with a floor, pedestal, animated orb, lights and camera.
- Remotion composition registration and fixed 300-frame / 30 FPS timing.
- Scene state derived from the current Remotion frame.

## Generate and run

From the repository root:

~~~bash
python tools/create_demo.py --projects-dir projects
cd projects/glowing-orb-demo
~~~

Then follow src/remotion/README.md to install approved runtime dependencies. Discover the composition and render:

~~~bash
npx remotion compositions src/remotion/index.tsx
npx remotion studio src/remotion/index.tsx
npx remotion render src/remotion/index.tsx GlowingOrbDemo renders/preview/glowing-orb-demo.mp4
~~~

Run static contracts from the repository root:

~~~bash
python tools/validate_render_bridge.py projects/glowing-orb-demo
python tools/validate_animation_library.py projects/glowing-orb-demo
~~~

## Runtime status

The repository includes the demo source and generator. A real MP4 is not included or claimed: runtime package installation, WebGL/Chromium rendering, visual inspection and final MP4 verification must be performed in an environment with approved dependencies.
