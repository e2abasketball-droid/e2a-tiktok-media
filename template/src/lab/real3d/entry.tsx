// Lab-only Remotion entry for real3d (does not touch src/Root.tsx):
//   cd template && npx remotion bundle src/lab/real3d/entry.tsx --out-dir /tmp/lab/real3d/bundle
//   flock /tmp/lab/render.lock npx remotion render /tmp/lab/real3d/bundle Real3D out.mp4 --props=props.json --gl=swangle --concurrency=2 ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Real3D, Real3DPlate, real3dFrames, real3dPlateFrames} from './Real3D';
import type {Real3DPlateProps, Real3DProps} from './Real3D';

const emptyPlay = {id: 'empty', title: '', duration: 1, players: [], tracks: {}, ball: [], marks: {}};
export const Real3DCompositions: React.FC = () => (
  <>
    <Composition id="Real3D" component={Real3D as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{} as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: real3dFrames(props as unknown as Real3DProps)})} />
    <Composition id="Real3DPlate" component={Real3DPlate as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{play: emptyPlay, t0: 0, t1: 1, cam: {pos: [0, 15, 6], target: [0, 4, 0], up: [0, 0, 1], fov: 60}} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: real3dPlateFrames(props as unknown as Real3DPlateProps)})} />
  </>
);
registerRoot(Real3DCompositions);
