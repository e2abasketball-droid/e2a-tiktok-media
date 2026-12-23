// Lab-only Remotion entry (v33guard, S2 w4; does not touch src/Root.tsx):
//   cd template && npx remotion bundle src/lab/v33guard/entry.tsx --out-dir /tmp/lab/v33guard/bundle
//   flock /tmp/lab/render.lock npx remotion render /tmp/lab/v33guard/bundle UseLogoRace out.mp4 --props='{"hook":"current"}' --log=verbose ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {UseLogoRace} from './useLogoRace';

export const V33GuardCompositions: React.FC = () => (
  <Composition id="UseLogoRace" component={UseLogoRace as unknown as React.FC<Record<string, unknown>>} durationInFrames={12} fps={30} width={270} height={480}
    defaultProps={{hook: 'current'} as unknown as Record<string, unknown>} />
);
registerRoot(V33GuardCompositions);
