// Lab-only Remotion entry for shotarc (does not touch src/Root.tsx):
//   cd template && flock /tmp/lab/render.lock npx remotion still src/lab/shotarc/entry.tsx ShotArcStill out.jpg --props=props.json \
//     --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=<headless shell>
// Props are built by tools/lab/shotarc/still_props.py.
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {ShotArcStill} from './ShotArcStill';

export const ShotArcCompositions: React.FC = () => (
  <Composition id="ShotArcStill" component={ShotArcStill as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30}
    width={1920} height={1080} defaultProps={{} as Record<string, unknown>} />
);
registerRoot(ShotArcCompositions);
