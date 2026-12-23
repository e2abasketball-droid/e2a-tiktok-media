// Lab-only Remotion entry for exp11 (does not touch src/Root.tsx):
//   cd template && npx remotion bundle src/lab/exp11/entry.tsx --out-dir /tmp/lab/exp11/bundle
//   flock /tmp/lab/render.lock npx remotion still|render /tmp/lab/exp11/bundle Exp11Gallery|Exp11Lab out --props=job.json --gl=swangle ...
// Props are made by tools/lab/exp11/make_jobs.py (plays shared by id so the props stay small).
import React from 'react';
import {Composition, registerRoot, useCurrentFrame} from 'remotion';
import type {Play} from '../../tactical/play.ts';
import {Exp11Lab, exp11Frames} from './EXP11';
import type {Exp11Props} from './EXP11';
import {CourtLab} from './court3d';
import {Chrono33Lab} from './chrono33';
import type {Chrono33Props} from './chrono33';
import type {CourtLabProps} from './court3d';

type Job = Omit<Exp11Props, 'play' | 'variants'> & {playId: string; variantIds?: string[]};
const hydrate = (plays: Record<string, Play>, j: Job): Exp11Props => ({...j, play: plays[j.playId], variants: j.variantIds?.map((v) => plays[v])});
/** gallery: frame i = job i, frozen (rate 0 shows t1). One browser for every still. */
const Exp11Gallery: React.FC<{plays: Record<string, Play>; jobs: Job[]}> = ({plays, jobs}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <Exp11Lab key={f} {...hydrate(plays, {...j, rate: 0, hold: 0})} /> : null;
};
const Exp11Clip: React.FC<{plays: Record<string, Play>; job: Job}> = ({plays, job}) => <Exp11Lab {...hydrate(plays, job)} />;

const Exp11CourtGallery: React.FC<{jobs: CourtLabProps[]}> = ({jobs}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <CourtLab key={f} {...j} /> : null;
};

/** wave 3 (chrono33): v33 chronophotography stills / covers, frame i = job i (props: tools/lab/exp11/make_jobs.py cover.json, ghosts.json) */
type CJob = Omit<Chrono33Props, 'play'> & {playId: string};
const Chrono33Gallery: React.FC<{plays: Record<string, Play>; jobs: CJob[]}> = ({plays, jobs}) => {
  const f = useCurrentFrame();
  const j = jobs[Math.min(jobs.length - 1, f)];
  return j ? <Chrono33Lab key={f} {...j} play={plays[j.playId]} /> : null;
};

export const Exp11Compositions: React.FC = () => (
  <>
    <Composition id="Exp11Gallery" component={Exp11Gallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{plays: {}, jobs: []} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
    <Composition id="Exp11Clip" component={Exp11Clip as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{plays: {}, job: {}} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: exp11Frames((props as unknown as {job: Job}).job)})} />
    <Composition id="Exp11CourtGallery" component={Exp11CourtGallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{jobs: []} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
    <Composition id="Chrono33Gallery" component={Chrono33Gallery as unknown as React.FC<Record<string, unknown>>} durationInFrames={1} fps={30} width={1080} height={1920}
      defaultProps={{plays: {}, jobs: []} as unknown as Record<string, unknown>}
      calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as unknown as {jobs: unknown[]}).jobs.length)})} />
  </>
);
registerRoot(Exp11Compositions);
