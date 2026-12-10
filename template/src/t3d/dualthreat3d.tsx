// 2026-12-09 (Stack Pick-and-Roll Remastered): E2A DYNAMIC DUAL THREAT SYSTEM + DYNAMIC STACK LINE (reusable, opt-in).
// One defender, two simultaneous offensive threats (roller + shooter), drawn from the REAL positions every frame (moves with
// the players, survives rewinds and freezes). The component never decides that a threat is open: every "open" surface is
// scaled by the real distance of the nearest defender (a space occupied by a defender is never painted as free), and the
// play validator (tools/stkr_validate.py) checks the reads.
//
//   {type: 'dualThreat', defender: 'X2', roller: 'O5', shooter: 'O2', others?: ['X1', 'X5'],
//    at?: {roller, shooter, def, links} (overlay seconds), resolve?: 'roll' | 'shooter', resolveAt?: overlay s,
//    prevT?: play time of the defender's previous spot (Defensive Responsibility Transfer), measure?: true}
//   State A  roller threat   green tracking ring + translucent lane from the roller towards the rim (opacity = how free it is)
//   State B  shooter threat  green tracking ring + translucent disc around the shooter (opacity = how free he is)
//   State C  dilemma          red ring on the defender + TWO DOTTED responsibility lines (round dots, white/coral: NOT the
//                             dashed movement routes, NOT the white dashed pass lines) defender -> roller, defender -> shooter
//   State D  reaction         `resolve`: the line he leaves fades, the threat he takes fades, his previous spot stays as a
//                             semi-transparent ring with a short dashed red trail (prevT); optional live gap in metres
//   {type: 'stackLine', a: 'O5', b: 'O2', c?: 'O1'}  temporary dashed gold line screener -> shooter (+ ball handler): the
//                             vertical STACK alignment, floor-anchored.
// Deterministic (play time + overlay age only). Floor graphics lifted 4-12 mm, depthWrite off, polygonOffset.
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt} from '../tactical/play.ts';
import {W3} from './Athlete';
import {floorQuad, textTex, yawAxes} from './telestration3d';

type V2 = [number, number];
export type DualThreatOv = {
  type: 'dualThreat';
  defender: string;
  roller: string;
  shooter: string;
  others?: string[];
  rim?: V2;
  at?: {roller?: number; shooter?: number; def?: number; links?: number};
  resolve?: 'roll' | 'shooter';
  resolveAt?: number;
  prevT?: number;
  measure?: boolean;
  zones?: boolean;
};
export type StackLineOv = {type: 'stackLine'; a: string; b: string; c?: string};

const GREEN = '#3DDC84';
const RED = '#E5483A';
const DOT = '#FFE1DC';
const GOLD = '#C9A24D';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
const tmat = (opacity: number, map: THREE.Texture) =>
  new THREE.MeshBasicMaterial({map, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3});
const annulus = (r0: number, r1: number) => new THREE.RingGeometry(r0, r1, 56, 1);
const disc = (r: number) => new THREE.CircleGeometry(r, 40);
const strip = (a: V2, b: V2, w: number, z: number) => {
  const d: V2 = [b[0] - a[0], b[1] - a[1]];
  const L = Math.hypot(d[0], d[1]) || 1;
  const n: V2 = [(-d[1] / L) * w * 0.5, (d[0] / L) * w * 0.5];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]],
    [a[0] - n[0], a[1] - n[1]]].flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const capsule = (a: V2, b: V2, r: number, z: number) => {
  // stadium shape a -> b with radius r (floor polygon)
  const d: V2 = [b[0] - a[0], b[1] - a[1]];
  const th = Math.atan2(d[1], d[0]);
  const pts: V2[] = [];
  for (let k = 0; k <= 16; k++) { const t = th + Math.PI / 2 + (k / 16) * Math.PI; pts.push([a[0] + Math.cos(t) * r, a[1] + Math.sin(t) * r]); }
  for (let k = 0; k <= 16; k++) { const t = th - Math.PI / 2 + (k / 16) * Math.PI; pts.push([b[0] + Math.cos(t) * r, b[1] + Math.sin(t) * r]); }
  const c: V2 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([c, ...pts].flatMap((q) => W3([q[0], q[1], z])), 3));
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) idx.push(0, 1 + i, 1 + ((i + 1) % pts.length));
  g.setIndex(idx);
  return g;
};
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t))) as V2;
const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const segDist = (p: V2, a: V2, b: V2) => {
  const v: V2 = [b[0] - a[0], b[1] - a[1]];
  const u = clamp(((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / Math.max(1e-9, v[0] * v[0] + v[1] * v[1]));
  return dist(p, [a[0] + u * v[0], a[1] + u * v[1]]);
};

/** dotted responsibility line: round dots every 0.24 m, growing from the defender */
const dots = (els: React.ReactNode[], key: string, a: V2, b: V2, grow: number, op: number, color: string) => {
  const L = dist(a, b) * grow;
  const n = Math.floor(Math.max(0, L - 0.55) / 0.24);
  const u: V2 = [(b[0] - a[0]) / (dist(a, b) || 1), (b[1] - a[1]) / (dist(a, b) || 1)];
  for (let k = 0; k <= n; k++) {
    const s = 0.5 + k * 0.24;
    els.push(<mesh key={`${key}${k}`} position={W3([a[0] + u[0] * s, a[1] + u[1] * s, 0.011])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(0.045)} material={mat(color, op)} />);
  }
};

export const DualThreat3D: React.FC<{play: Play; pt: number; o: DualThreatOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = Math.max(0, Math.min(play.duration, pt));
  const at = o.at ?? {};
  const fin = (k?: number, d = 0.3) => a * eo((o.age - (k ?? 0)) / d);
  const rim: V2 = o.rim ?? [0, 1.575];
  const X = Pos(play, o.defender, t), R = Pos(play, o.roller, t), S = Pos(play, o.shooter, t);
  const defs = [o.defender, ...(o.others ?? [])].map((id) => Pos(play, id, t));
  const res = o.resolve && o.resolveAt !== undefined ? eo((o.age - o.resolveAt) / 0.4) : 0;
  const keepRoll = o.resolve === 'shooter' ? 1 : 1 - res;     // he stays with the shooter -> the roll stays a threat
  const keepShoot = o.resolve === 'roll' ? 1 : 1 - res;       // he helps on the roll -> the shooter stays a threat
  const lineRoll = o.resolve === 'roll' ? 1 : 1 - res;        // his responsibility line towards the threat he takes stays
  const lineShoot = o.resolve === 'shooter' ? 1 : 1 - res;
  const els: React.ReactNode[] = [];
  // ---------------- State A: roller lane towards the rim (opacity = freedom of the lane)
  const kr = fin(at.roller, 0.35);
  if (kr > 0.004) {
    const d: V2 = [rim[0] - R[0], rim[1] - R[1]];
    const L = Math.hypot(d[0], d[1]);
    const e: V2 = L > 0.3 ? [R[0] + (d[0] / L) * Math.min(1.8, L - 0.3), R[1] + (d[1] / L) * Math.min(1.8, L - 0.3)] : R;
    const occ = Math.min(...defs.map((p) => segDist(p, R, e)));
    const free = clamp((occ - 0.45) / 0.7);
    const k = kr * keepRoll;
    if (o.zones !== false && free > 0.02) els.push(<mesh key="rz" geometry={capsule(R, e, 0.55, 0.005)} material={mat(GREEN, 0.2 * free * k)} />);
    els.push(<mesh key="rr" position={W3([R[0], R[1], 0.01])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.44, 0.5)} material={mat(GREEN, 0.95 * k)} />);
  }
  // ---------------- State B: shooter space (opacity = distance to the nearest defender)
  const ks = fin(at.shooter, 0.35) * keepShoot;
  if (ks > 0.004) {
    const near = Math.min(...defs.map((p) => dist(p, S)));
    const free = clamp((near - 1.0) / 1.3);
    if (o.zones !== false && free > 0.02) els.push(<mesh key="sz" position={W3([S[0], S[1], 0.005])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(0.95)} material={mat(GREEN, 0.2 * free * ks)} />);
    els.push(<mesh key="sr" position={W3([S[0], S[1], 0.01])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.44, 0.5)} material={mat(GREEN, 0.95 * ks)} />);
    if (o.measure && near < 9) {
      const nd = defs.reduce((b, p) => (dist(p, S) < dist(b, S) ? p : b), defs[0]);
      const {right, up} = yawAxes(0);
      const tt = textTex(`${near.toFixed(1)} M`, '#FFFFFF', true);
      const mid: V2 = [(S[0] + nd[0]) / 2, (S[1] + nd[1]) / 2];
      els.push(<mesh key="ms" geometry={strip(S, nd, 0.03, 0.009)} material={mat('#FFFFFF', 0.55 * ks)} />);
      els.push(<mesh key="mt" geometry={floorQuad([mid[0], mid[1] + 0.35], right, up, 0.34 * tt.aspect, 0.34, 0.014)} material={tmat(0.95 * ks, tt.tex)} />);
    }
  }
  // ---------------- State C: the defender + two DOTTED responsibility lines
  const kd = fin(at.def, 0.25);
  if (kd > 0.004) {
    els.push(<mesh key="xr" position={W3([X[0], X[1], 0.01])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.44, 0.52)} material={mat(RED, 0.95 * kd)} />);
    els.push(<mesh key="xf" position={W3([X[0], X[1], 0.009])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(0.44)} material={mat(RED, 0.14 * kd)} />);
  }
  const kl = fin(at.links, 0.3);
  if (kl > 0.004) {
    const g1 = eo((o.age - (at.links ?? 0)) / 0.35), g2 = eo((o.age - (at.links ?? 0) - 0.15) / 0.35);
    if (lineRoll > 0.01) dots(els, 'lr', X, R, g1, 0.95 * kl * lineRoll, DOT);
    if (lineShoot > 0.01) dots(els, 'ls', X, S, g2, 0.95 * kl * lineShoot, DOT);
  }
  // ---------------- State D: previous spot of the defender (semi-transparent) + short dashed red trail to where he is now
  if (o.prevT !== undefined && res > 0.01) {
    const P = Pos(play, o.defender, o.prevT);
    els.push(<mesh key="pv" position={W3([P[0], P[1], 0.008])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.4, 0.46)} material={mat('#FFFFFF', 0.45 * a * res)} />);
    const L = dist(P, X);
    if (L > 0.9) {
      const u: V2 = [(X[0] - P[0]) / L, (X[1] - P[1]) / L];
      for (let s = 0.5; s < L - 0.55; s += 0.3) {
        els.push(<mesh key={`pt${s.toFixed(2)}`} geometry={strip([P[0] + u[0] * s, P[1] + u[1] * s], [P[0] + u[0] * Math.min(L - 0.55, s + 0.17), P[1] + u[1] * Math.min(L - 0.55, s + 0.17)], 0.07, 0.01)}
          material={mat(RED, 0.8 * a * res)} />);
      }
    }
  }
  return <group>{els}</group>;
};

export const StackLine3D: React.FC<{play: Play; pt: number; o: StackLineOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = Math.max(0, Math.min(play.duration, pt));
  const ids = [o.c, o.a, o.b].filter(Boolean) as string[];
  const P = ids.map((id) => Pos(play, id, t));
  const els: React.ReactNode[] = [];
  const grow = eo(o.age / 0.45);
  for (let i = 0; i + 1 < P.length; i++) {
    const p = P[i], q = P[i + 1];
    const L = dist(p, q);
    if (L < 0.9) continue;
    const u: V2 = [(q[0] - p[0]) / L, (q[1] - p[1]) / L];
    const s1 = 0.48, s2 = 0.48 + (L - 0.96) * grow;
    for (let s = s1; s < s2; s += 0.26) {
      els.push(<mesh key={`k${i}${s.toFixed(2)}`} geometry={strip([p[0] + u[0] * s, p[1] + u[1] * s], [p[0] + u[0] * Math.min(s2, s + 0.15), p[1] + u[1] * Math.min(s2, s + 0.15)], 0.07, 0.009)}
        material={mat(GOLD, 0.95 * a)} />);
    }
  }
  return <group>{els}</group>;
};
