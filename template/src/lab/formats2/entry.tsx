// Lab-only Remotion entry for the formatsB prototypes (does not touch src/Root.tsx). Rendered with a SMALL public dir that holds
// the fonts, the 2026 logo and the pre-rendered plates (tools/lab/formats/build_format2.py prepares it):
//   flock /tmp/lab/render.lock npx remotion render src/lab/formats2/entry.tsx Format2 out.mp4 --props=props.json --public-dir=PUB ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Format2} from './Format2';
import type {Format2Props} from './Format2';

export const Formats2Compositions: React.FC = () => (
  <Composition id="Format2" component={Format2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={30} fps={30} width={1080} height={1920}
    defaultProps={{format: 'mind', duration: 1, play: {id: 'empty', title: '', duration: 1, players: [], tracks: {}, ball: [], marks: {}}, segs: [], overlays: [], subs: [], titles: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, Math.round((props as unknown as Format2Props).duration * 30))})} />
);
registerRoot(Formats2Compositions);
