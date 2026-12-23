// Lab-only Remotion entry for the integration demo (does not touch src/Root.tsx):
//   npx remotion still src/lab/integ/entry.tsx IntegDemo out.png --props=props.json --frame=N ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {tactical3dDuration} from '../../t3d/Tactical3D';
import type {Episode3} from '../../t3d/Tactical3D';
import {IntegDemo} from './IntegDemo';

const Root: React.FC = () => (
  <Composition id="IntegDemo" component={IntegDemo as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{episode: {id: 'empty', title: '', voice: '', words: [{text: 'x', start: 0, end: 1}], tail: 0, plays: {}, shots: []}} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => {
      const ep = (props as unknown as {episode: Episode3}).episode;
      const fps = ep.fps ?? 30;
      return {fps, durationInFrames: Math.max(1, Math.ceil(tactical3dDuration(ep) * fps))};
    }} />
);
registerRoot(Root);
