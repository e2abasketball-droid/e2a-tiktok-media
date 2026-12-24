// Lab-only Remotion entry for vis3 (does not touch src/Root.tsx):
//   cd template && npx remotion bundle src/lab/vis3/entry.tsx --out-dir /tmp/lab/vis3/bundle
//   flock /tmp/lab/render.lock npx remotion still /tmp/lab/vis3/bundle VIS3Lab out.png --props=job.json --gl=swangle ...
import React from 'react';
import {Composition, registerRoot, useCurrentFrame} from 'remotion';
import type {Play} from '../../tactical/play.ts';
import {VIS3Lab, vis3Frames} from './VIS3Lab';
import type {VIS3LabProps} from './VIS3Lab';
import {VIS3AssetsRace} from './raceProbe';

/** gallery: frame i = job i (frozen at t0). Plays are shared by id so the props stay small. One browser for every still. */
type GalleryJob = Omit<VIS3LabProps, 'play'> & {playId: string};
const VIS3Gallery: React.FC<{plays: Record<string, Play>; jobs: GalleryJob[]}> = ({plays, jobs}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <VIS3Lab key={f} {...j} play={plays[j.playId]} rate={0} /> : null;
};

export const VIS3Compositions: React.FC = () => (
  <>
  <Composition id="VIS3Lab" component={VIS3Lab as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{play: {id: 'empty', title: '', duration: 1, players: [], tracks: {}, ball: [], marks: {}}, t0: 0, t1: 0, rate: 1, cams: [], layers: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: vis3Frames(props as unknown as VIS3LabProps)})} />
  <Composition id="VIS3Gallery" component={VIS3Gallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
    defaultProps={{plays: {}, jobs: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
  <Composition id="VIS3AssetsRace" component={VIS3AssetsRace as unknown as React.FC<Record<string, unknown>>} durationInFrames={12} fps={30} width={270} height={480}
    defaultProps={{hook: 'engine'} as unknown as Record<string, unknown>} />
  </>
);
registerRoot(VIS3Compositions);
