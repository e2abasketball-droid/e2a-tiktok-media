// E2A MG2: bind MG2 screen-space components to Tactical3D players / ball through ../project3d.ts (pure, no three.js).
// Kept in its own file so the 2D gallery does not bundle the tactical sampler.
//   const feet = playerTrack3D(episode, 'O3', {z: 0}, tStart, tEnd);   // Key[] in 1080x1920 px
//   <PlayerHighlight at={feet}/>   <PlayerTag at={playerTrack3D(episode,'O3',{z:2.05},a,b)} number="3"/>
// Sequence offset: the returned keys use COMPOSITION seconds; if the overlay lives in a <Sequence from={s}>, pass `offset = s / fps`.
import {makeProjector, playerScreen, shotViewAt} from '../project3d';
import type {AnchorOpts, EpisodeLike} from '../project3d';
import {arcPoints3D} from './core2';
import type {Key, Pt, V3} from './core2';

/** keyframes of a player's screen position between t0 and t1 (composition seconds); invisible samples are skipped */
export const playerTrack3D = (ep: EpisodeLike, id: string, o: AnchorOpts, t0: number, t1: number, step = 1 / 30, offset = 0): Key[] => {
  const out: Key[] = [];
  for (let t = t0; t <= t1 + 1e-9; t += step) {
    const s = playerScreen(ep, t, id, o);
    if (s && s.visible) out.push({t: +(t - offset).toFixed(4), p: [s.x, s.y]});
  }
  return out;
};

/** a true 3D ball arc (court metres) projected with the camera on screen at composition time t: path + floor shadow for BallTrajectory */
export const ballArcScreen = (ep: EpisodeLike, t: number, from: V3, to: V3, apexZ: number, n = 40, W = 1080, H = 1920): {path: Pt[]; floor: Pt[]} => {
  const v = shotViewAt(ep, t);
  const pr = makeProjector(v.cam, W, H);
  const arc = arcPoints3D(from, to, apexZ, n);
  return {
    path: arc.map((q) => { const s = pr.project(q); return [s.x, s.y] as Pt; }),
    floor: arc.map((q) => { const s = pr.project([q[0], q[1], 0]); return [s.x, s.y] as Pt; }),
  };
};
