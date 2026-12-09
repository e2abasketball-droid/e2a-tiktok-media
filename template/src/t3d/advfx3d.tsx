// 2026-12-09 (Stack Pick-and-Roll Remastered V2): E2A ADVANCED TACTICAL GRAPHICS (reusable, opt-in overlays).
// Every element is computed every frame from the REAL play tracks / ball (survives slow motion, freezes and rewinds); nothing is a
// hand-placed decoration. Floor graphics lie on the court (lifted 5-14 mm, depthWrite off, polygonOffset) so players always stand
// on top of them; nothing is drawn through a body (corridors and lines are trimmed at the bodies).
//
//  {type:'separation', a:'O1', b:'X1', meters?:true}            E2A DYNAMIC DEFENSIVE SEPARATION: thin line attacker <-> defender,
//      trimmed at both bodies, + optional live CENTRE-TO-CENTRE distance in metres (play metres = court metres), updated per frame.
//  {type:'spaceReveal', player:'O2', defenders:['X2','X5','X1'], minFree?:1.2, maxR?:1.3}
//      E2A DYNAMIC SPACE REVEAL V3: soft translucent space around a receiver, sized by the REAL distance to the nearest defender and
//      pushed away from him; invisible while a defender is within `minFree` m (a guarded space is never painted as free).
//  {type:'corridor', src:'O1', dst:'O5', dstT?: play time of the catch spot, defenders:[...], t1: play time of the pass}
//      E2A DYNAMIC PASSING CORRIDOR: very light lane passer -> receiver, width from the REAL clearance of the nearest defender to
//      the lane (narrows when a defender closes it), drawn progressively, gone once the pass is thrown (the pass dash takes over).
//  {type:'ballTrail', len?:0.35}   E2A BALL FLIGHT TRACKING: short fading streak behind the ball while it is in flight (shot or
//      pass), from the real ball positions (never a drawn parabola).
//  {type:'focusArc', player:'X2', targets:[[playT, 'O2'], [playT, 'O5']]}
//      E2A DEFENSIVE RESPONSIBILITY ARC: a short floor arc in front of the defender pointing to the attacker he is RESPONSIBLE for
//      (play data). It is NOT eye tracking: it shows his assignment and when it changes (smooth 0.3 s turn).
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt, sample} from '../tactical/play.ts';
import {W3} from './Athlete';
import {floorQuad, textTex, yawAxes} from './telestration3d';

type V2 = [number, number];
export type SeparationOv = {type: 'separation'; a: string; b: string; meters?: boolean; color?: string};
export type SpaceRevealOv = {type: 'spaceReveal'; player: string; defenders: string[]; minFree?: number; maxR?: number};
export type CorridorOv = {type: 'corridor'; src: string; dst: string; dstT?: number; defenders: string[]; t1?: number};
export type BallTrailOv = {type: 'ballTrail'; len?: number};
export type FocusArcOv = {type: 'focusArc'; player: string; targets: [number, string][]; color?: string};

const GREEN = '#3DDC84';
const RED = '#E5483A';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, f = -2) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: f, polygonOffsetUnits: f});
const tmat = (opacity: number, map: THREE.Texture) =>
  new THREE.MeshBasicMaterial({map, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3});
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t))) as V2;
const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const segDist = (p: V2, a: V2, b: V2) => {
  const v: V2 = [b[0] - a[0], b[1] - a[1]];
  const u = clamp(((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / Math.max(1e-9, v[0] * v[0] + v[1] * v[1]));
  return dist(p, [a[0] + u * v[0], a[1] + u * v[1]]);
};
const quad = (pts: V2[], z: number) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const strip = (a: V2, b: V2, w: number, z: number) => {
  const L = dist(a, b) || 1;
  const n: V2 = [(-(b[1] - a[1]) / L) * w * 0.5, ((b[0] - a[0]) / L) * w * 0.5];
  return quad([[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]], [a[0] - n[0], a[1] - n[1]]], z);
};
/** tapered strip: width w0 at a -> w1 at b */
const taper = (a: V2, b: V2, w0: number, w1: number, z: number) => {
  const L = dist(a, b) || 1;
  const n: V2 = [-(b[1] - a[1]) / L, (b[0] - a[0]) / L];
  return quad([[a[0] + n[0] * w0 / 2, a[1] + n[1] * w0 / 2], [b[0] + n[0] * w1 / 2, b[1] + n[1] * w1 / 2],
    [b[0] - n[0] * w1 / 2, b[1] - n[1] * w1 / 2], [a[0] - n[0] * w0 / 2, a[1] - n[1] * w0 / 2]], z);
};
const ellipse = (c: V2, rx: number, ry: number, ang: number, z: number) => {
  const N = 48;
  const pts: number[] = [...W3([c[0], c[1], z])];
  for (let k = 0; k <= N; k++) {
    const t = (k / N) * Math.PI * 2;
    const x = Math.cos(t) * rx, y = Math.sin(t) * ry;
    pts.push(...W3([c[0] + x * Math.cos(ang) - y * Math.sin(ang), c[1] + x * Math.sin(ang) + y * Math.cos(ang), z]));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  const idx: number[] = [];
  for (let k = 1; k <= N; k++) idx.push(0, k, k + 1);
  g.setIndex(idx);
  return g;
};
const arc = (c: V2, r0: number, r1: number, a0: number, a1: number, z: number) => {
  const N = 20, pts: number[] = [];
  for (let k = 0; k <= N; k++) {
    const t = a0 + ((a1 - a0) * k) / N;
    pts.push(...W3([c[0] + Math.cos(t) * r0, c[1] + Math.sin(t) * r0, z]), ...W3([c[0] + Math.cos(t) * r1, c[1] + Math.sin(t) * r1, z]));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  const idx: number[] = [];
  for (let k = 0; k < N; k++) idx.push(2 * k, 2 * k + 1, 2 * k + 3, 2 * k, 2 * k + 3, 2 * k + 2);
  g.setIndex(idx);
  return g;
};

export const Separation3D: React.FC<{play: Play; pt: number; o: SeparationOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const A = Pos(play, o.a, pt), B = Pos(play, o.b, pt);
  const L = dist(A, B);
  if (L < 0.75) return null;
  const u: V2 = [(B[0] - A[0]) / L, (B[1] - A[1]) / L];
  const grow = eo(o.age / 0.3);
  const p0: V2 = [A[0] + u[0] * 0.36, A[1] + u[1] * 0.36];
  const p1: V2 = [A[0] + u[0] * (0.36 + (L - 0.72) * grow), A[1] + u[1] * (0.36 + (L - 0.72) * grow)];
  const col = o.color ?? '#FFFFFF';
  const els: React.ReactNode[] = [<mesh key="l" geometry={strip(p0, p1, 0.035, 0.012)} material={mat(col, 0.8 * a)} />];
  // end ticks
  const n: V2 = [-u[1], u[0]];
  for (const [k, q] of [['t0', p0], ['t1', p1]] as [string, V2][])
    els.push(<mesh key={k} geometry={strip([q[0] - n[0] * 0.12, q[1] - n[1] * 0.12], [q[0] + n[0] * 0.12, q[1] + n[1] * 0.12], 0.035, 0.012)} material={mat(col, 0.8 * a * grow)} />);
  if (o.meters && grow > 0.6) {
    const {right, up} = yawAxes(0);
    const tt = textTex(`${L.toFixed(1)} M`, '#FFFFFF', true);
    const mid: V2 = [(A[0] + B[0]) / 2 + n[0] * 0.32, (A[1] + B[1]) / 2 + n[1] * 0.32];
    els.push(<mesh key="tx" geometry={floorQuad(mid, right, up, 0.3 * tt.aspect, 0.3, 0.014)} material={tmat(0.95 * a, tt.tex)} />);
  }
  return <group>{els}</group>;
};

export const SpaceReveal3D: React.FC<{play: Play; pt: number; o: SpaceRevealOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const P = Pos(play, o.player, pt);
  const D = o.defenders.map((id) => Pos(play, id, pt));
  const nd = D.reduce((b, q) => (dist(q, P) < dist(b, P) ? q : b), D[0]);
  const near = dist(nd, P);
  const minFree = o.minFree ?? 1.2;
  const free = clamp((near - minFree) / 1.4);
  if (free <= 0.01) return null;
  const r = (o.maxR ?? 1.3) * (0.45 + 0.55 * free);
  const away: V2 = [(P[0] - nd[0]) / (near || 1), (P[1] - nd[1]) / (near || 1)];
  const c: V2 = [P[0] + away[0] * r * 0.28, P[1] + away[1] * r * 0.28];
  const ang = Math.atan2(away[1], away[0]);
  const k = a * eo(o.age / 0.35);
  // soft edge: three nested layers
  return (
    <group>
      <mesh geometry={ellipse(c, r * 1.12, r * 0.92, ang, 0.005)} material={mat(GREEN, 0.07 * free * k)} />
      <mesh geometry={ellipse(c, r * 0.95, r * 0.78, ang, 0.006)} material={mat(GREEN, 0.09 * free * k)} />
      <mesh geometry={ellipse(c, r * 0.72, r * 0.6, ang, 0.007)} material={mat(GREEN, 0.11 * free * k)} />
    </group>
  );
};

export const Corridor3D: React.FC<{play: Play; pt: number; o: CorridorOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const S = Pos(play, o.src, pt);
  const R = Pos(play, o.dst, o.dstT !== undefined ? Math.max(pt, o.dstT) : pt);
  const L = dist(S, R);
  if (L < 1.6) return null;
  const clear = Math.min(...o.defenders.map((id) => segDist(Pos(play, id, pt), S, R)));
  const w = clamp(2 * (clear - 0.3), 0.0, 1.0);
  if (w < 0.12) return null;
  const gone = o.t1 !== undefined ? 1 - eo((pt - o.t1) / 0.15) : 1;
  const k = a * gone;
  if (k <= 0.01) return null;
  const u: V2 = [(R[0] - S[0]) / L, (R[1] - S[1]) / L];
  const grow = eo(o.age / 0.4);
  const p0: V2 = [S[0] + u[0] * 0.5, S[1] + u[1] * 0.5];
  const p1: V2 = [S[0] + u[0] * (0.5 + (L - 1.0) * grow), S[1] + u[1] * (0.5 + (L - 1.0) * grow)];
  return (
    <group>
      <mesh geometry={taper(p0, p1, w * 0.55, w, 0.006)} material={mat('#FFFFFF', 0.13 * k)} />
      <mesh geometry={taper(p0, p1, w * 0.3, w * 0.55, 0.007)} material={mat('#FFFFFF', 0.08 * k)} />
    </group>
  );
};

export const BallTrail3D: React.FC<{play: Play; pt: number; o: BallTrailOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const f = sample(play, pt);
  if (!f.ball.inFlight) return null;
  const len = o.len ?? 0.35, N = 14;
  const els: React.ReactNode[] = [];
  for (let i = 1; i <= N; i++) {
    const t = pt - (len * i) / N;
    const g = sample(play, Math.max(0, t));
    if (!g.ball.inFlight) break;
    const q = g.ball.pos;
    const f1 = 1 - i / (N + 1);
    els.push(<mesh key={i} position={W3([q[0], q[1], q[2]])}>
      <sphereGeometry args={[0.055 * f1 + 0.012, 10, 8]} />
      <meshBasicMaterial color="#FFF3D6" transparent opacity={0.55 * f1 * a} depthWrite={false} toneMapped={false} />
    </mesh>);
  }
  return <group>{els}</group>;
};

export const FocusArc3D: React.FC<{play: Play; pt: number; o: FocusArcOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const P = Pos(play, o.player, pt);
  const ang = (id: string) => { const q = Pos(play, id, pt); return Math.atan2(q[1] - P[1], q[0] - P[0]); };
  let cur = ang(o.targets[0][1]);
  for (let i = 1; i < o.targets.length; i++) {
    const [ts, id] = o.targets[i];
    const w = eo((pt - ts) / 0.3);
    if (w <= 0) break;
    const b = ang(id);
    let d = b - cur;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    cur = cur + d * w;
  }
  const k = a * eo(o.age / 0.3);
  const half = 0.42;
  return (
    <group>
      <mesh geometry={arc(P, 0.6, 0.7, cur - half, cur + half, 0.012)} material={mat(o.color ?? RED, 0.85 * k)} />
      <mesh geometry={arc(P, 0.52, 0.6, cur - half * 0.7, cur + half * 0.7, 0.011)} material={mat(o.color ?? RED, 0.25 * k)} />
    </group>
  );
};
