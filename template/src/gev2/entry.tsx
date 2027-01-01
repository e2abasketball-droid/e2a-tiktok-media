// E2A Graphics Engine V2: separate Remotion entry (nothing is registered in the production Root.tsx).
//   scripts/gev2-bundle.sh /tmp/gev2/bundle/v2 ; node scripts/gev2-stills.mjs jobs.json
import React from 'react';
import {Composition, registerRoot, Sequence} from 'remotion';
import type {EditSpec} from './edit/Edit';
import {Gev2Edit, sizeOf, timelineOf} from './edit/Edit';
import {Gev2Scene} from './Gev2Scene';
import type {Gev2Spec} from './World';

type P = {spec: Gev2Spec};
type C = {shots: Gev2Spec[]; fps?: number; width?: number; height?: number};
const Still: React.FC<P> = ({spec}) => <Gev2Scene spec={spec} />;
const Clip: React.FC<C> = ({shots, fps = 30}) => {
  let at = 0;
  return (
    <>
      {shots.map((s, i) => {
        const n = Math.round((s.duration ?? 5) * fps), from = at;
        at += n;
        return <Sequence key={i} from={from} durationInFrames={n}><Gev2Scene spec={s} /></Sequence>;
      })}
    </>
  );
};
const D: Gev2Spec = {anim: 'gev2/anim/spain-a-roll-ss.v33.anim.json', camera: [{at: 0, rig: {type: 'orbit', target: [0, 3.6, 0.9], dist: 13.5, pitch: 52, yaw: 8, fov: 40}}], duration: 5};
const Root: React.FC = () => (
  <>
    <Composition id="Gev2Still" component={Still as React.FC<any>} width={1080} height={1920} fps={30} durationInFrames={150} defaultProps={{spec: D}}
      calculateMetadata={({props}) => { const s = (props as unknown as P).spec; return {fps: s.fps ?? 30, width: s.width ?? 1080, height: s.height ?? 1920, durationInFrames: Math.max(1, Math.round((s.duration ?? 5) * (s.fps ?? 30)))}; }} />
    <Composition id="Gev2Clip" component={Clip as React.FC<any>} width={1080} height={1920} fps={30} durationInFrames={150} defaultProps={{shots: [D]}}
      calculateMetadata={({props}) => { const c = props as unknown as C, f = c.fps ?? 30; return {fps: f, width: c.width ?? 1080, height: c.height ?? 1920, durationInFrames: Math.max(1, c.shots.reduce((n, s) => n + Math.round((s.duration ?? 5) * f), 0))}; }} />
    <Composition id="Gev2Edit" component={Gev2Edit as React.FC<any>} width={1080} height={1920} fps={30} durationInFrames={150} defaultProps={{shots: [D]}}
      calculateMetadata={({props}) => { const c = props as unknown as EditSpec; return {fps: c.fps ?? 30, ...sizeOf(c), durationInFrames: Math.max(1, timelineOf(c).total)}; }} />
    {/* Zone Busters 11, Double Low Post vs 3-2 (owner brief 1 Jan 2027): its own id, same renderer; the edit comes as props
        (tools/gev2/pieces/zb11.py -> upgrade.py -> placement.py; node scripts/gev2-export.mjs <edit> <out> --comp E2A-ZB-11-Double-Low-Post) */}
    <Composition id="E2A-ZB-11-Double-Low-Post" component={Gev2Edit as React.FC<any>} width={1080} height={1920} fps={30} durationInFrames={648} defaultProps={{shots: [D]}}
      calculateMetadata={({props}) => { const c = props as unknown as EditSpec; return {fps: c.fps ?? 30, ...sizeOf(c), durationInFrames: Math.max(1, timelineOf(c).total)}; }} />
  </>
);
registerRoot(Root);
