// 2026-12-14 (E2A Originals EP04 The Triangle Offense): E2A CINEMATIC ENGINE 2.0, reusable opt-in floor graphics.
// Everything is recomputed every frame from the REAL play tracks (works under freezes, slow motion and match cuts).
//
//  {type:'triGeom', ids:['O1','O2','O5'], anchors:[[x,y],[x,y],[x,y]], tol?:1.4, draw?:0.9, fill?:0.10, color?, nodes?:true}
//      E2A DYNAMIC TRIANGLE GEOMETRY: a triangle ANCHORED TO THE THREE PLAYERS (not to the screen). Edges are revealed one by one
//      (draw s for the three), nodes sit under each vertex, a very light fill appears last. FORMATION INTEGRITY: when any vertex
//      moves more than `tol` m away from its formation spot (anchors) the shape dissolves progressively (edge opacity follows the
//      integrity), so the geometry exists only while the formation exists. Without anchors it never dissolves.
//  {type:'passNet', holder?:'O5', receivers:['O1','O2','O3','O4'], defenders:[...], minClear?:0.9, color?}
//      E2A LIVE PASSING NETWORK: thin dashed lines from the ball holder (auto from the ball when `holder` is omitted) to each
//      receiver, visible ONLY while the real clearance of the lane (nearest defender to the segment release point -> 0.9 m short of
//      the receiver) is above `minClear` (default 0.7 m); the
//      opacity follows the clearance, so a lane closes on screen when a defender closes it. Hidden while the ball is in flight
//      (the executed pass is drawn by the ball itself / ballTrail).
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt, sample} from '../tactical/play.ts';
import {W3} from './Athlete';

type V2 = [number, number];
export type TriGeomOv = {type: 'triGeom'; ids: [string, string, string]; anchors?: [V2, V2, V2]; tol?: number; draw?: number; fill?: number;
  color?: string; nodes?: boolean; width?: number};
export type PassNetOv = {type: 'passNet'; holder?: string; receivers: string[]; defenders: string[]; minClear?: number; color?: string};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t))) as V2;
const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const segDist = (p: V2, a: V2, b: V2) => {
  const v: V2 = [b[0] - a[0], b[1] - a[1]];
  const u = clamp(((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / Math.max(1e-9, v[0] * v[0] + v[1] * v[1]));
  return dist(p, [a[0] + u * v[0], a[1] + u * v[1]]);
};
const mat = (color: string, opacity: number, f = -2) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: f, polygonOffsetUnits: f});
const strip = (a: V2, b: V2, w: number, z: number, dash = 0) => {
  const L = dist(a, b) || 1;
  const u: V2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L];
  const n: V2 = [-u[1] * w * 0.5, u[0] * w * 0.5];
  const pos: number[] = [];
  const idx: number[] = [];
  const pieces: [number, number][] = [];
  if (dash > 0) for (let s = 0; s < L; s += dash * 2) pieces.push([s, Math.min(L, s + dash)]);
  else pieces.push([0, L]);
  pieces.forEach(([s0, s1], k) => {
    const p0: V2 = [a[0] + u[0] * s0, a[1] + u[1] * s0];
    const p1: V2 = [a[0] + u[0] * s1, a[1] + u[1] * s1];
    pos.push(...W3([p0[0] + n[0], p0[1] + n[1], z]), ...W3([p1[0] + n[0], p1[1] + n[1], z]), ...W3([p1[0] - n[0], p1[1] - n[1], z]), ...W3([p0[0] - n[0], p0[1] - n[1], z]));
    idx.push(4 * k, 4 * k + 1, 4 * k + 2, 4 * k, 4 * k + 2, 4 * k + 3);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
const tri = (p: V2[], z: number) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2]);
  return g;
};
const ring = (c: V2, r0: number, r1: number, z: number) => {
  const N = 40, pts: number[] = [], idx: number[] = [];
  for (let k = 0; k <= N; k++) {
    const t = (k / N) * Math.PI * 2;
    pts.push(...W3([c[0] + Math.cos(t) * r0, c[1] + Math.sin(t) * r0, z]), ...W3([c[0] + Math.cos(t) * r1, c[1] + Math.sin(t) * r1, z]));
  }
  for (let k = 0; k < N; k++) idx.push(2 * k, 2 * k + 1, 2 * k + 3, 2 * k, 2 * k + 3, 2 * k + 2);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  g.setIndex(idx);
  return g;
};

/** formation integrity 0..1 (1 = every vertex within 60 % of tol from its spot) */
export const triIntegrity = (play: Play, o: TriGeomOv, pt: number) => {
  if (!o.anchors) return 1;
  const tol = o.tol ?? 1.4;
  const dev = Math.max(...o.ids.map((id, k) => dist(Pos(play, id, pt), o.anchors![k])));
  return clamp(1 - (dev - tol * 0.6) / (tol * 0.4));
};

export const TriGeom3D: React.FC<{play: Play; pt: number; o: TriGeomOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const P = o.ids.map((id) => Pos(play, id, pt));
  const integ = triIntegrity(play, o, pt);
  const k = a * integ;
  if (k <= 0.01) return null;
  const col = o.color ?? '#FFFFFF';
  const draw = o.draw ?? 0.9;
  const w = 0.07 * (o.width ?? 1);
  const els: React.ReactNode[] = [];
  // trim the edges at the bodies (0.42 m) so no line is drawn under a player's feet
  const trim = (A: V2, B: V2, u: number): [V2, V2] | null => {
    const L = dist(A, B);
    if (L < 1.0) return null;
    const d: V2 = [(B[0] - A[0]) / L, (B[1] - A[1]) / L];
    const s0 = 0.42, s1 = 0.42 + (L - 0.84) * u;
    return [[A[0] + d[0] * s0, A[1] + d[1] * s0], [A[0] + d[0] * s1, A[1] + d[1] * s1]];
  };
  for (let e = 0; e < 3; e++) {
    const u = eo((o.age - (draw / 3) * e) / (draw / 3));
    if (u <= 0) continue;
    const seg = trim(P[e], P[(e + 1) % 3], u);
    if (!seg) continue;
    els.push(<mesh key={`g${e}`} geometry={strip(seg[0], seg[1], w * 4.2, 0.008)} material={mat(col, 0.1 * k)} />);
    els.push(<mesh key={`e${e}`} geometry={strip(seg[0], seg[1], w, 0.012)} material={mat(col, 0.92 * k)} />);
  }
  if (o.nodes !== false)
    P.forEach((q, i) => {
      const u = eo((o.age - (draw / 3) * i) / 0.25);
      if (u > 0) els.push(<mesh key={`n${i}`} geometry={ring(q, 0.5 * u, 0.56 * u, 0.011)} material={mat(col, 0.85 * k)} />);
    });
  const fu = eo((o.age - draw) / 0.4);
  if (fu > 0) els.push(<mesh key="f" geometry={tri(P, 0.006)} material={mat(col, (o.fill ?? 0.1) * fu * k)} />);
  return <group>{els}</group>;
};

export const PassNet3D: React.FC<{play: Play; pt: number; o: PassNetOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const f = sample(play, pt) as unknown as {ball: {holder?: string; inFlight?: string | false}};
  if (f.ball.inFlight) return null;
  const h = o.holder ?? f.ball.holder;
  if (!h) return null;
  const S = Pos(play, h, pt);
  const minC = o.minClear ?? 0.7;
  const col = o.color ?? '#FFFFFF';
  const D = o.defenders.map((id) => Pos(play, id, pt));
  const els: React.ReactNode[] = [];
  o.receivers.filter((r) => r !== h).forEach((r, i) => {
    const R = Pos(play, r, pt);
    const L = dist(S, R);
    if (L < 1.8) return;
    const d: V2 = [(R[0] - S[0]) / L, (R[1] - S[1]) / L];
    const a0: V2 = [S[0] + d[0] * 0.6, S[1] + d[1] * 0.6];
    // the lane = release point -> 0.9 m short of the receiver (his own defender guarding the catch does not close the lane)
    const r0: V2 = [R[0] - d[0] * 0.9, R[1] - d[1] * 0.9];
    const clear = Math.min(...D.map((q) => segDist(q, a0, r0)));
    const open = clamp((clear - minC) / 0.45);
    if (open <= 0.02) return;
    const grow = eo((o.age - 0.08 * i) / 0.35);
    if (grow <= 0) return;
    const b: V2 = [S[0] + d[0] * (0.6 + (L - 1.1) * grow), S[1] + d[1] * (0.6 + (L - 1.1) * grow)];
    els.push(<mesh key={r} geometry={strip(a0, b, 0.045, 0.012, 0.28)} material={mat(col, 0.75 * open * a)} />);
  });
  return <group>{els}</group>;
};
