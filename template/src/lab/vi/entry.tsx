// Lab-only Remotion entry for Visual Intelligence 2.0 (does not touch src/Root.tsx):
//   cd template && npx remotion still src/lab/vi/entry.tsx VILab3D out.png --props=props.json --frame=0 ...
import React from 'react';
import {Composition, registerRoot, useCurrentFrame} from 'remotion';
import {VILab3D, viLabFrames} from './VILab3D';
import type {VILab3DProps} from './VILab3D';

/** gallery: frame i = still i (rate 0 = frozen at t0), so ONE render process makes every still (one browser start) */
const VIGallery: React.FC<{jobs: VILab3DProps[]}> = ({jobs}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <VILab3D key={f} {...j} rate={0} /> : null;
};

export const VICompositions: React.FC = () => (
  <>
  <Composition id="VILab3D" component={VILab3D as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{play: {id: 'empty', title: '', duration: 1, players: [], tracks: {}, ball: [], marks: {}}, t0: 0, t1: 0, rate: 1, cams: [], layers: [], title: ''} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: viLabFrames(props as unknown as VILab3DProps)})} />
  <Composition id="VIGallery" component={VIGallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{jobs: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
  </>
);
registerRoot(VICompositions);
