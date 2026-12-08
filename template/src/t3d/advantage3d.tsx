// 2026-12-08 (Triple Screen Zone Overload V2): E2A DYNAMIC NUMERICAL ADVANTAGE (reusable, opt-in).
// Shows a LOCAL, TEMPORARY numerical advantage (2 vs 1, 3 vs 2, 4 vs 3 ...) from the REAL positions of the players that the
// episode declares as part of it. The component never decides that an advantage exists: the play generator / validator does
// (e.g. tools/tsz_validate.py checks that X3 is the nearest defender to both threats and that every other defender is screened
// or recovering). Everything is floor-anchored and recomputed every frame (moves with the players, survives rewinds).
//   attackers   offensive threats of the advantage (green tracking rings, staggered by `at.rings` + 0.25 s each)
//   defenders   defenders who must answer them (red ring)
//   helpers     defenders still trying to recover (thin white ring: present, NOT erased)
//   style       'area'     = translucent green surface: padded hull of attackers + defenders (+ ball), edge band
//               'triangle' = thin connections between all of them + very light fill of the raw polygon
//               'both'
//   links       dashed red dilemma lines from each defender to each attacker (temporary, not man assignments)
//   focus       ids to keep at full strength; the other attackers / links dim (sequential read comparison)
//   at          per-element appearance times in overlay seconds: {rings, def, links, area, helpers}
// Counter: screen item {type: 'advCount', players: [...], nA: 2, nD: 1, sub?: 'NUMERICAL ADVANTAGE'} in Tactical3D.tsx,
// projected next to the advantage (2 green, VS white, 1 red). Deterministic (play time + overlay age only).
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt, rawBallAt} from '../tactical/play.ts';
import {W3} from './Athlete';

type V2 = [number, number];
export type NumAdvOv = {
  type: 'numAdvantage';
  attackers: string[];
  defenders: string[];
  helpers?: string[];
  style?: 'area' | 'triangle' | 'both';
  links?: boolean;
  ball?: boolean;
  pad?: number;
  green?: string;
  red?: string;
  areaOpacity?: number;
  ringR?: number;
  focus?: string[];
  at?: {rings?: number; def?: number; links?: number; area?: number; helpers?: number};
};

const GREEN = '#3DDC84';
const RED = '#E5483A';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
const quad = (p: [number, number, number][]) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap((q) => W3(q)), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const strip = (a: V2, b: V2, w: number, z: number) => {
  const d: V2 = [b[0] - a[0], b[1] - a[1]];
  const L = Math.hypot(d[0], d[1]) || 1;
  const n: V2 = [(-d[1] / L) * w * 0.5, (d[0] / L) * w * 0.5];
  return quad([[a[0] + n[0], a[1] + n[1], z], [b[0] + n[0], b[1] + n[1], z], [b[0] - n[0], b[1] - n[1], z], [a[0] - n[0], a[1] - n[1], z]]);
};
const poly = (pts: V2[], z: number) => {
  const g = new THREE.BufferGeometry();
  const c: V2 = [pts.reduce((s, q) => s + q[0], 0) / pts.length, pts.reduce((s, q) => s + q[1], 0) / pts.length];
  g.setAttribute('position', new THREE.Float32BufferAttribute([c, ...pts].flatMap((q) => W3([q[0], q[1], z])), 3));
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) idx.push(0, 1 + i, 1 + ((i + 1) % pts.length));
  g.setIndex(idx);
  return g;
};
const annulus = (r0: number, r1: number) => new THREE.RingGeometry(r0, r1, 56, 1);
const disc = (r: number) => new THREE.CircleGeometry(r, 48);
const hull2 = (pts: V2[]): V2[] => {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (P.length < 3) return P;
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const q of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of [...P].reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return [...lo.slice(0, -1), ...up.slice(0, -1)];
};
const chaikin = (p: V2[], it = 2): V2[] => {
  let q = p;
  for (let k = 0; k < it; k++) {
    const o: V2[] = [];
    for (let i = 0; i < q.length; i++) {
      const a = q[i], b = q[(i + 1) % q.length];
      o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);
    }
    q = o;
  }
  return q;
};
const dashes = (a: V2, b: V2, dash = 0.28, gap = 0.18, phase = 0): [V2, V2][] => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const u: V2 = [(b[0] - a[0]) / (L || 1), (b[1] - a[1]) / (L || 1)];
  const out: [V2, V2][] = [];
  for (let s = -((phase % (dash + gap)) + dash + gap); s < L; s += dash + gap) {
    const s0 = Math.max(0, s), s1 = Math.min(L, s + dash);
    if (s1 > s0 + 0.02) out.push([[a[0] + u[0] * s0, a[1] + u[1] * s0], [a[0] + u[0] * s1, a[1] + u[1] * s1]]);
  }
  return out;
};
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t))) as V2;

export const NumAdvantage3D: React.FC<{play: Play; pt: number; o: NumAdvOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = Math.max(0, Math.min(play.duration, pt));
  const G = o.green ?? GREEN, R = o.red ?? RED;
  const at = o.at ?? {};
  const st = o.style ?? 'area';
  const rr = o.ringR ?? 0.52;
  const fin = (k?: number, d = 0.3) => a * eo((o.age - (k ?? 0)) / d);
  const isF = (id: string) => !o.focus || o.focus.includes(id);
  const A = o.attackers.map((id) => Pos(play, id, t));
  const Dd = o.defenders.map((id) => Pos(play, id, t));
  const els: React.ReactNode[] = [];
  // area / triangle (under everything)
  const ka = fin(at.area, 0.35);
  if (ka > 0.004) {
    const pts: V2[] = [...A, ...Dd];
    if (o.ball) { const b = rawBallAt(play, t).pos; pts.push([b[0], b[1]]); }
    if (st === 'area' || st === 'both') {
      const pad = o.pad ?? 0.95;
      const ring: V2[] = [];
      pts.forEach((p) => { for (let k = 0; k < 16; k++) { const th = (k / 16) * Math.PI * 2; ring.push([p[0] + Math.cos(th) * pad, p[1] + Math.sin(th) * pad]); } });
      const h = chaikin(hull2(ring), 2);
      els.push(<mesh key="af" geometry={poly(h, 0.004)} material={mat(G, (o.areaOpacity ?? 0.2) * ka)} />);
      for (let i = 0; i < h.length; i++) {
        els.push(<mesh key={`ae${i}`} geometry={strip(h[i], h[(i + 1) % h.length], 0.07, 0.005)} material={mat(G, 0.75 * ka)} />);
      }
    }
    if ((st === 'triangle' || st === 'both') && pts.length >= 3) {
      const h = hull2(pts);
      if (st === 'triangle') els.push(<mesh key="tf" geometry={poly(h, 0.004)} material={mat(G, 0.1 * ka)} />);
      for (let i = 0; i < h.length; i++) {
        els.push(<mesh key={`te${i}`} geometry={strip(h[i], h[(i + 1) % h.length], 0.05, 0.006)} material={mat('#FFFFFF', 0.7 * ka)} />);
      }
    }
  }
  // helpers: still there, still recovering (thin white ring)
  const kh = fin(at.helpers, 0.3);
  if (kh > 0.004) (o.helpers ?? []).forEach((id, j) => {
    const p = Pos(play, id, t);
    els.push(<mesh key={`h${j}`} position={W3([p[0], p[1], 0.008])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.4, 0.45)} material={mat('#FFFFFF', 0.45 * kh)} />);
  });
  // dilemma links
  const kl = fin(at.links, 0.35);
  if (o.links !== false && kl > 0.004) Dd.forEach((d, i) => A.forEach((p, j) => {
    const grow = eo((o.age - (at.links ?? 0) - 0.12 * j) / 0.35);
    if (grow <= 0) return;
    const e: V2 = [d[0] + (p[0] - d[0]) * grow, d[1] + (p[1] - d[1]) * grow];
    const dim = isF(o.attackers[j]) ? 1 : 0.25;
    dashes(d, e, 0.26, 0.16, o.age * 0.6).forEach(([s0, s1], k) =>
      els.push(<mesh key={`l${i}${j}${k}`} geometry={strip(s0, s1, 0.05, 0.009)} material={mat(R, 0.85 * kl * dim)} />));
  }));
  // tracking rings
  A.forEach((p, j) => {
    const k = fin((at.rings ?? 0) + 0.25 * j, 0.25) * (isF(o.attackers[j]) ? 1 : 0.3);
    if (k <= 0.004) return;
    const pop = 1 + 0.25 * Math.max(0, 1 - (o.age - (at.rings ?? 0) - 0.25 * j) / 0.25);
    els.push(<mesh key={`ra${j}`} position={W3([p[0], p[1], 0.01])} rotation={[-Math.PI / 2, 0, 0]} scale={[pop, pop, pop]} geometry={annulus(rr - 0.08, rr)} material={mat(G, 0.95 * k)} />);
    els.push(<mesh key={`rf${j}`} position={W3([p[0], p[1], 0.009])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(rr - 0.08)} material={mat(G, 0.16 * k)} />);
  });
  Dd.forEach((p, j) => {
    const k = fin(at.def, 0.25);
    if (k <= 0.004) return;
    els.push(<mesh key={`rd${j}`} position={W3([p[0], p[1], 0.01])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(rr - 0.08, rr)} material={mat(R, 0.95 * k)} />);
    els.push(<mesh key={`rdf${j}`} position={W3([p[0], p[1], 0.009])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(rr - 0.08)} material={mat(R, 0.14 * k)} />);
  });
  return <group>{els}</group>;
};
