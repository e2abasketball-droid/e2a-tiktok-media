// E2A Padel Studio V2: separate Remotion entry (nothing is registered in the production Root.tsx).
//   node scripts/padel-bundle.mjs ; node scripts/padel-render.mjs <film.json> ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {PadelFilm} from './Film';
import type {Film} from './spec';

const D: Film = {id: 'demo', anim: 'padel/padel002.anim.json', fps: 30, width: 1080, height: 1920, duration: 5, tier: 'DEVELOPMENT', titles: [], subs: [], safe: {top: 220, bottom: 380, side: 60},
  shots: [{id: 'a', from: 0, to: 5, time: [[0, 0], [5, 5]], cam: [{at: 0, pos: [9, -4, 7], tgt: [0, 9, 0.6], fov: 50}], hide: ['near', 'right']}]};
const Root: React.FC = () => (
  <Composition id="PadelFilm" component={PadelFilm as React.FC<any>} width={1080} height={1920} fps={30} durationInFrames={150} defaultProps={{film: D}}
    calculateMetadata={({props}) => { const f = (props as unknown as {film: Film}).film; return {fps: f.fps, width: f.width, height: f.height, durationInFrames: Math.max(1, Math.round(f.duration * f.fps))}; }} />
);
registerRoot(Root);
