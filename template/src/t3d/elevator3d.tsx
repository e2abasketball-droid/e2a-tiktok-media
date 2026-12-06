// E2A 3D engine — DYNAMIC SCREENING CORRIDOR / ELEVATOR DOORS (2026-12-06, Box Elevator, owner brief sec. 14A).
// Two low, translucent "door leaves" anchored to the two screeners' REAL positions (they stand on the floor at the inner
// edge of each body, parallel to the cutter's lane, ~0.75 m high: they never hide a player), plus a floor corridor between
// the inner edges whose width is the LIVE free gap (centre-to-centre gap minus one body width). It is computed every frame
// from the play, so it opens, narrows and shuts exactly with the players. When the free gap falls under `shutGap` the
// corridor collapses into a bright seam and, once, a short "doors shut" flash runs along it. Optional chevrons show the
// direction of travel (cutter's axis) while the corridor is open. No elevator props, no mechanics on the players.
// Deterministic (play time + overlay age only), depth-tested, lifted 9-16 mm above the floor.
import React from 'react';
import * as THREE from 'three';
import type {V2} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {posAt} from '../tactical/play.ts';
import {W3} from './Athlete';

export type ElevatorDoorsOv = {
  type: 'elevatorDoors';
  /** the two screeners (door leaves), e.g. ['O4', 'O5'] */
  doors: [string, string];
  /** cutter id: chevrons point along his direction of travel through the corridor */
  cutter?: string;
  /** unit direction of travel through the corridor (engine x, y); default = perpendicular to the doors, towards +y */
  axis?: V2;
  /** door leaf height (m, default 0.75) and length along the lane (m, default 1.15) */
  h?: number;
  len?: number;
  /** body width removed from the centre-to-centre gap (m, default 0.62) */
  body?: number;
  /** free gap at which the doors read as SHUT (m, default 0.62) */
  shutGap?: number;
  /** play time at which the doors shut (for the one-off flash; default = detected from the gap) */
  shutAt?: number;
  /** chevrons on the corridor floor while open (default true) */
  chevrons?: boolean;
  color?: string;
  shutColor?: string;
  /** global opacity multiplier */
  opacity?: number;
};

const GOLD = '#FFC447', WHITE = '#FFFFFF';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, add = false) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    ...(add ? {blending: THREE.AdditiveBlending} : {}), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});

/** quad from 4 world points (x, y, z) */
const quad = (p: [number, number, number][]) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap((q) => W3(q)), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
/** floor strip along a segment */
const strip = (a: V2, b: V2, w: number, z: number) => {
  const d: V2 = [b[0] - a[0], b[1] - a[1]];
  const L = Math.hypot(d[0], d[1]) || 1;
  const n: V2 = [(-d[1] / L) * w * 0.5, (d[0] / L) * w * 0.5];
  return quad([[a[0] + n[0], a[1] + n[1], z], [b[0] + n[0], b[1] + n[1], z], [b[0] - n[0], b[1] - n[1], z], [a[0] - n[0], a[1] - n[1], z]]);
};

export const ElevatorDoors3D: React.FC<{play: Play; pt: number; o: ElevatorDoorsOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = Math.max(0, Math.min(play.duration, pt));
  const P = (id: string, tt = t): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, tt)));
  const A = P(o.doors[0]), B = P(o.doors[1]);
  const d: V2 = [B[0] - A[0], B[1] - A[1]];
  const gap = Math.hypot(d[0], d[1]) || 1e-6;
  const n: V2 = [d[0] / gap, d[1] / gap];                         // across the corridor (A -> B)
  let ax: V2 = [-n[1], n[0]];                                       // along the corridor
  const want = o.axis ?? [0, 1];
  if (ax[0] * want[0] + ax[1] * want[1] < 0) ax = [-ax[0], -ax[1]];
  const body = o.body ?? 0.62, shutGap = o.shutGap ?? 0.62;
  const free = gap - body;
  const len = o.len ?? 1.15, h = o.h ?? 0.75;
  const col = o.color ?? GOLD, scol = o.shutColor ?? WHITE;
  const k = a * (o.opacity ?? 1);
  const rise = eo(o.age / 0.35);
  // shut moment: given, else the first play time at which the free gap falls under shutGap (searched backwards 1.5 s)
  let tShut = o.shutAt;
  if (tShut === undefined && free < shutGap) {
    tShut = t;
    for (let s = t; s > t - 1.5; s -= 1 / 60) {
      const g2 = Math.hypot(P(o.doors[1], s)[0] - P(o.doors[0], s)[0], P(o.doors[1], s)[1] - P(o.doors[0], s)[1]) - body;
      if (g2 >= shutGap) break;
      tShut = s;
    }
  }
  const shut = tShut !== undefined && t >= tShut;
  const openK = clamp((free - shutGap) / 0.5);                     // 0 = shut .. 1 = wide open
  const els: React.ReactNode[] = [];
  // inner edges of the two leaves (half a body from each screener's centre, towards the other)
  const ea: V2 = [A[0] + n[0] * body * 0.5, A[1] + n[1] * body * 0.5];
  const eb: V2 = [B[0] - n[0] * body * 0.5, B[1] - n[1] * body * 0.5];
  const hl = len * 0.5;
  const leaf = (e: V2, key: string) => {
    const p0: V2 = [e[0] - ax[0] * hl, e[1] - ax[1] * hl], p1: V2 = [e[0] + ax[0] * hl, e[1] + ax[1] * hl];
    const hh = h * rise;
    const c = shut ? scol : col;
    els.push(<mesh key={`${key}p`} geometry={quad([[p0[0], p0[1], 0.012], [p1[0], p1[1], 0.012], [p1[0], p1[1], hh], [p0[0], p0[1], hh]])} material={mat(c, (shut ? 0.26 : 0.2) * k)} />);
    // bright top edge + two posts (reads at phone size, never a solid wall)
    els.push(<mesh key={`${key}t`} geometry={quad([[p0[0], p0[1], hh - 0.035], [p1[0], p1[1], hh - 0.035], [p1[0], p1[1], hh], [p0[0], p0[1], hh]])} material={mat(c, 0.95 * k)} />);
    for (const [q, s] of [[p0, 'a'], [p1, 'b']] as [V2, string][]) {
      const w: V2 = [ax[0] * 0.025, ax[1] * 0.025];
      els.push(<mesh key={`${key}${s}`} geometry={quad([[q[0] - w[0], q[1] - w[1], 0.012], [q[0] + w[0], q[1] + w[1], 0.012], [q[0] + w[0], q[1] + w[1], hh], [q[0] - w[0], q[1] - w[1], hh]])} material={mat(c, 0.8 * k)} />);
    }
    els.push(<mesh key={`${key}f`} geometry={strip(p0, p1, 0.07, 0.014)} material={mat(c, 0.95 * k)} />);
  };
  leaf(ea, 'A');
  leaf(eb, 'B');
  // corridor floor: the live free gap between the inner edges
  if (!shut && free > 0.05) {
    const c0: V2 = [(ea[0] + eb[0]) / 2, (ea[1] + eb[1]) / 2];
    const fw = Math.max(0.02, free);
    const q = (s: number, r: number): [number, number, number] => [c0[0] + ax[0] * s * hl * 1.7 + n[0] * r * fw * 0.5, c0[1] + ax[1] * s * hl * 1.7 + n[1] * r * fw * 0.5, 0.01];
    els.push(<mesh key="cf" geometry={quad([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)])} material={mat(col, (0.12 + 0.16 * openK) * k * rise)} />);
    if (o.chevrons ?? true) {
      for (let i = 0; i < 3; i++) {
        const ph = ((o.age * 1.1 + i / 3) % 1) - 0.5;              // chevrons flow along the travel direction
        const cc: V2 = [c0[0] + ax[0] * ph * hl * 3.0, c0[1] + ax[1] * ph * hl * 3.0];
        const wv = Math.min(0.42, fw * 0.42);
        const tip: V2 = [cc[0] + ax[0] * 0.18, cc[1] + ax[1] * 0.18];
        const la: V2 = [cc[0] + n[0] * wv, cc[1] + n[1] * wv], lb: V2 = [cc[0] - n[0] * wv, cc[1] - n[1] * wv];
        const fa = (1 - Math.abs(ph) * 2) * openK * k * rise;
        els.push(<mesh key={`cv${i}a`} geometry={strip(la, tip, 0.07, 0.015)} material={mat(col, 0.85 * fa)} />);
        els.push(<mesh key={`cv${i}b`} geometry={strip(lb, tip, 0.07, 0.015)} material={mat(col, 0.85 * fa)} />);
      }
    }
  }
  // shut: seam between the leaves + one flash along it
  if (shut) {
    const since = t - (tShut as number);
    const fl = 1 - clamp(since / 0.45);
    const s0: V2 = [ea[0] - ax[0] * hl * 0.9, ea[1] - ax[1] * hl * 0.9];
    const c0: V2 = [(ea[0] + eb[0]) / 2, (ea[1] + eb[1]) / 2];
    const sa: V2 = [c0[0] - ax[0] * hl, c0[1] - ax[1] * hl], sb: V2 = [c0[0] + ax[0] * hl, c0[1] + ax[1] * hl];
    void s0;
    els.push(<mesh key="sm" geometry={strip(sa, sb, 0.09 + 0.25 * fl, 0.016)} material={mat(scol, (0.7 + 0.3 * fl) * k)} />);
    if (fl > 0) els.push(<mesh key="sg" geometry={strip(ea, eb, 0.9 * fl + 0.2, 0.011)} material={mat(scol, 0.35 * fl * k, true)} />);
  }
  return <group>{els}</group>;
};
