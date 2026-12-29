// E2A Sports Engine: its own Remotion entry. The production Root.tsx and the padel studio (compositions PadelFilm V1 / V2) stay as they are.
//   node scripts/e2a-engine.mjs bundle | render | bench ...
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import type {EngineFilm} from './core/scene/film';
import {EngineFilmView} from './EngineFilm';
const D: EngineFilm = {id: 'e2a-engine-default', anim: 'padel/padel002.anim.json', fps: 30, width: 1920, height: 1080, duration: 8, engine: {quality: 'PREVIEW', client: 'e2a'}, titles: [], subs: [], safe: {top: 64, bottom: 84, side: 84}, shots: [{id: 'a', from: 0, to: 8, time: [[0, 1], [8, 9]], camera: {use: 'CAM_01'}, hide: ['near', 'plates']}]};
const Root: React.FC = () => (
  <Composition id="E2ASportsEngine" component={EngineFilmView as React.FC<any>} width={1920} height={1080} fps={30} durationInFrames={240} defaultProps={{film: D}}
    calculateMetadata={({props}) => { const f = (props as unknown as {film: EngineFilm}).film; return {fps: f.fps, width: f.width, height: f.height, durationInFrames: Math.max(1, Math.round(f.duration * f.fps))}; }} />
);
registerRoot(Root);
