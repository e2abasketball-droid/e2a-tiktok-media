// E2A Learn DESIGN LAB: read-only "clock" of a Tactical3D episode at a global time t.
// Re-derives exactly what Tactical3D computes (current shot, local time, play time through the remap, 3D camera) using the
// engine's own exported helpers, so 2D design layers can follow the 3D picture (spotlight on a player, freeze detection,
// live distances, cut classification) WITHOUT touching the engine. Pure functions + one hook; deterministic.
import {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {V3} from '../../tactical/geometry.ts';
import {localResolver, makeTacticalResolver, remapAt, resolveRemap} from '../../tactical/edit.ts';
import type {RemapKey} from '../../tactical/edit.ts';
import {posAt} from '../../tactical/play.ts';
import type {Play} from '../../tactical/play.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import type {Cam3, CamKey3} from '../../t3d/camera3d.ts';
import * as THREE from 'three';

/* eslint-disable @typescript-eslint/no-explicit-any */
export type EpisodeLike = {words: {text: string; start: number; end: number}[]; tail: number; plays: Record<string, any>; shots: any[]; fps?: number};
/** same formula as tactical3dDuration (src/t3d/Tactical3D.tsx), restated so this module does not pull the whole engine */
export const episodeDuration = (ep: EpisodeLike) => ep.words[ep.words.length - 1].end + ep.tail;
export type Laid = {shot: any; start: number; end: number; index: number};

export const layoutShots = (ep: EpisodeLike): Laid[] => {
  const T = makeTacticalResolver(ep.words);
  const starts = ep.shots.map((s, i) => (i === 0 ? 0 : T(s.at)));
  const total = episodeDuration(ep);
  return ep.shots.map((shot, i) => ({shot, start: starts[i], end: i + 1 < starts.length ? starts[i + 1] : total, index: i}));
};

export type ClockState = {
  t: number; laid: Laid; lt: number; pt: number; play: Play;
  /** play seconds per real second (1 = real time, 0 = freeze, < 0 = rewind) */ speed: number;
  /** seconds since the current freeze started (play time constant), or -1 when not frozen */ frozenFor: number;
  cam: Cam3; toLocal: (a: any) => number;
};

export const clockAt = (ep: EpisodeLike, laidAll: Laid[], t: number): ClockState => {
  const T = makeTacticalResolver(ep.words);
  const laid = laidAll.find((l) => t >= l.start && t < l.end) ?? laidAll[laidAll.length - 1];
  const lt = t - laid.start;
  const toLocal = localResolver(T, laid.start, laid.end);
  const play = ep.plays[laid.shot.play] as Play;
  const rm = resolveRemap(laid.shot.remap as RemapKey[], play, toLocal);
  const pt = remapAt(rm, lt);
  const speed = (remapAt(rm, lt + 1 / 120) - remapAt(rm, lt - 1 / 120)) * 60;
  // freeze age: walk back while play time stays constant (resolution 1/30 s, max 20 s)
  let frozenFor = -1;
  if (Math.abs(speed) < 1e-3) {
    frozenFor = 0;
    for (let k = 1; k < 600; k++) {
      const l2 = lt - k / 30;
      if (l2 < 0 || Math.abs(remapAt(rm, l2) - pt) > 1e-4) break;
      frozenFor = k / 30;
    }
  }
  const cam = camera3At(play, (laid.shot.camera as (Omit<CamKey3, 'at'> & {at: any})[]).map((k) => ({...k, at: toLocal(k.at)})), lt, pt);
  return {t, laid, lt, pt, play, speed, frozenFor, cam, toLocal};
};

/** same maths as projector() in src/t3d/overlays3d.tsx (engine world -> three: [x, z, -y]), restated so the design layer
 *  and its tests do not import the whole overlay library */
const W3 = (p: V3): [number, number, number] => [p[0], p[2], -p[1]];
export const projector = (cam: Cam3, W: number, H: number) => {
  const c = new THREE.PerspectiveCamera(cam.fov, W / H, 0.1, 120);
  c.position.set(...W3(cam.pos));
  c.up.set(...W3(cam.up));
  c.lookAt(...W3(cam.target));
  if (cam.roll) c.rotateZ((cam.roll * Math.PI) / 180);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  return (p: V3) => {
    const v = new THREE.Vector3(...W3(p)).project(c);
    return {x: ((v.x + 1) / 2) * W, y: ((1 - v.y) / 2) * H, visible: v.z < 1 && v.z > -1};
  };
};

export const useLearnClock = (ep: EpisodeLike) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const laid = useMemo(() => layoutShots(ep), [ep]);
  const st = clockAt(ep, laid, frame / fps);
  const project = projector(st.cam, width, height);
  return {...st, laidAll: laid, project, W: width, H: height, fps};
};

/** player position on the floor at play time pt (metres) */
export const playerAt = (play: Play, id: string, pt: number): [number, number] | null => {
  const tr = (play as any).tracks?.[id];
  if (!tr) return null;
  const p = posAt(tr, pt);
  return [p[0], p[1]];
};

/** centre of a player's body projected to the screen (z = 1.0 m) */
export const playerScreen = (project: (p: V3) => {x: number; y: number; visible: boolean}, play: Play, id: string, pt: number, z = 1.0) => {
  const p = playerAt(play, id, pt);
  return p ? project([p[0], p[1], z]) : null;
};
