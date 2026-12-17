// 2026-12-10 (Triple Impact V2, owner brief sec. 21-26 / 59-63): E2A VISUAL SYSTEM V2 - reusable, opt-in zone overlays.
// Everything is recomputed every frame from the REAL play tracks (survives slow motion, freezes and rewinds); floor-only,
// depthWrite off + polygonOffset so players always stand on top and court lines stay visible through the fills.
//
//  {type:'respCells', ids:['X1'..'X5'], focus?:[[age, ids[], dimOthers?]], merge?:{ids, at, out?, color?, label?}, ...}
//      E2A INDIVIDUAL RESPONSIBILITY MAP V2: one soft surface per defender = an ellipse around him clipped by the bisectors with
//      his team-mates (adjacent areas never overlap, a small gap separates them) and by the half-court. Because the cells are
//      derived from the live positions they ADJUST while the defenders move (rotations, Live Zone Morphing): never rigid
//      territories, never a coverage percentage. Cells pop in one by one (`stagger`), the `focus` steps brighten a group and dim
//      the others, and `merge` (DEFENSIVE COVERAGE MERGE V2) draws one smoothed collective surface around the cells of a group
//      (e.g. the 3 low defenders of the 2-3 = PROTECT THE BASKET, the 3 high defenders of the 3-2 = PRESSURE THE WINGS).
//  {type:'driveWindow', player:'O2', target:[x,y], defenders:[...], on?:playT, off?:playT, maxLen?:5, halfAngle?:26}
//      E2A DYNAMIC SPACE COMPRESSION V2 (drive): green wedge from the ball handler toward the target (rim). Its length is the REAL
//      free distance ahead = min(distance to target, distance to the nearest defender inside the cone - body radius). It shrinks
//      as help defenders step into the lane and fades when there is no room left (the attacker must stop or pass). Illustrative,
//      never a scoring probability.
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt} from '../tactical/play.ts';
import {W3} from './Athlete';

type V2 = [number, number];
export type RespCellsOv = {
  type: 'respCells'; ids: string[]; rx?: number; ry?: number; gap?: number; color?: string; opacity?: number; stagger?: number;
  bounds?: [number, number, number, number]; focus?: [number, string[], number?][];
  merge?: {ids: string[]; at: number; out?: number; color?: string; pad?: number}; colors?: Record<string, string>;
};
export type DriveWindowOv = {
  type: 'driveWindow'; player: string; target: V2; defenders: string[]; on?: number; off?: number; maxLen?: number; halfAngle?: number;
  color?: string; body?: number;
};
export type ZoneV2Ov = RespCellsOv | DriveWindowOv;

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, f = -2) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: f, polygonOffsetUnits: f});
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], clamp(t, 0, play.duration)) as V2;

const fan = (pts: V2[], z: number) => {
  const g = new THREE.BufferGeometry();
  const c: V2 = [pts.reduce((s, q) => s + q[0], 0) / pts.length, pts.reduce((s, q) => s + q[1], 0) / pts.length];
  g.setAttribute('position', new THREE.Float32BufferAttribute([c, ...pts].flatMap((q) => W3([q[0], q[1], z])), 3));
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) idx.push(0, 1 + i, 1 + ((i + 1) % pts.length));
  g.setIndex(idx);
  return g;
};
const outline = (pts: V2[], w: number, z: number) => {
  // closed ribbon (one geometry): miter-free quads per edge, good enough for smooth polygons
  const pos: number[] = [];
  const idx: number[] = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const L = Math.hypot(dx, dy) || 1;
    const nx = (-dy / L) * w * 0.5, ny = (dx / L) * w * 0.5;
    const k = pos.length / 3;
    [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]].forEach((q) => pos.push(...W3([q[0], q[1], z])));
    idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
// Sutherland-Hodgman: keep the side of the line where (p - m).n <= 0
const clipHalf = (poly: V2[], m: V2, n: V2): V2[] => {
  const out: V2[] = [];
  const f = (p: V2) => (p[0] - m[0]) * n[0] + (p[1] - m[1]) * n[1];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const fa = f(a), fb = f(b);
    if (fa <= 0) out.push(a);
    if ((fa <= 0) !== (fb <= 0)) {
      const t = fa / (fa - fb);
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    }
  }
  return out;
};
const chaikin = (p: V2[], it = 2): V2[] => {
  let q = p;
  for (let k = 0; k < it; k++) {
    const o: V2[] = [];
    for (let i = 0; i < q.length; i++) { const a = q[i], b = q[(i + 1) % q.length]; o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); }
    q = o;
  }
  return q;
};
const hull2 = (pts: V2[]): V2[] => {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (P.length < 3) return P;
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const q of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of [...P].reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return [...lo.slice(0, -1), ...up.slice(0, -1)];
};

export const cellOf = (me: V2, mates: V2[], rx: number, ry: number, gap: number, b: [number, number, number, number]): V2[] => {
  let poly: V2[] = [];
  for (let i = 0; i < 40; i++) { const th = (i / 40) * Math.PI * 2; poly.push([me[0] + Math.cos(th) * rx, me[1] + Math.sin(th) * ry]); }
  for (const q of mates) {
    const d: V2 = [q[0] - me[0], q[1] - me[1]];
    const L = Math.hypot(d[0], d[1]);
    if (L < 1e-3) continue;
    const n: V2 = [d[0] / L, d[1] / L];
    const m: V2 = [me[0] + d[0] / 2 - n[0] * gap / 2, me[1] + d[1] / 2 - n[1] * gap / 2];
    poly = clipHalf(poly, m, n);
    if (poly.length < 3) return [];
  }
  const [x0, x1, y0, y1] = b;
  poly = clipHalf(poly, [x1, 0], [1, 0]);
  poly = clipHalf(poly, [x0, 0], [-1, 0]);
  poly = clipHalf(poly, [0, y1], [0, 1]);
  poly = clipHalf(poly, [0, y0], [0, -1]);
  return poly.length >= 3 ? chaikin(poly, 2) : [];
};

export const ZoneV23D: React.FC<{play: Play; pt: number; o: ZoneV2Ov & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = clamp(pt, 0, play.duration);
  const els: React.ReactNode[] = [];
  if (o.type === 'respCells') {
    const P = o.ids.map((id) => Pos(play, id, t));
    const b = o.bounds ?? [-7.4, 7.4, 0.15, 9.0];
    const col = o.color ?? '#6EC6F2';
    // focus: the last step whose age has passed (crossfaded over 0.35 s)
    const steps = o.focus ?? [];
    const wOf = (id: string, s: [number, string[], number?] | undefined) => (s ? (s[1].includes(id) ? 1 : s[2] ?? 0.35) : 1);
    let cur: [number, string[], number?] | undefined, prv: [number, string[], number?] | undefined;
    for (const s of steps) if (o.age >= s[0]) { prv = cur; cur = s; }
    const mixF = cur ? eo((o.age - cur[0]) / 0.35) : 1;
    o.ids.forEach((id, j) => {
      const kin = eo((o.age - (o.stagger ?? 0.12) * j) / 0.4);
      const wf = wOf(id, prv) + (wOf(id, cur) - wOf(id, prv)) * mixF;
      const k = a * kin * wf;
      if (k <= 0.004) return;
      const mates = P.filter((_, q) => q !== j);
      const cell = cellOf(P[j], mates, o.rx ?? 2.3, o.ry ?? 2.0, o.gap ?? 0.45, b);
      if (!cell.length) return;
      const c = o.colors?.[id] ?? col;
      els.push(<mesh key={`f${j}`} geometry={fan(cell, 0.006 + 0.0004 * j)} material={mat(c, (o.opacity ?? 0.22) * k)} renderOrder={2} />);
      els.push(<mesh key={`e${j}`} geometry={outline(cell, 0.06, 0.0075 + 0.0004 * j)} material={mat(c, 0.6 * k)} renderOrder={2} />);
    });
    if (o.merge) {
      const m = o.merge;
      const km = a * eo((o.age - m.at) / 0.5) * (m.out != null ? 1 - eo((o.age - m.out) / 0.35) : 1);
      if (km > 0.004) {
        const pts: V2[] = [];
        m.ids.forEach((id) => {
          const j = o.ids.indexOf(id);
          if (j < 0) return;
          const cell = cellOf(P[j], P.filter((_, q) => q !== j), o.rx ?? 2.3, o.ry ?? 2.0, 0.0, b);
          pts.push(...cell);
        });
        if (pts.length >= 3) {
          const h = chaikin(hull2(pts), 3);
          const mc = m.color ?? '#C9A24D';
          els.push(<mesh key="mf" geometry={fan(h, 0.0095)} material={mat(mc, 0.16 * km, -3)} renderOrder={3} />);
          els.push(<mesh key="me" geometry={outline(h, 0.13, 0.0105)} material={mat(mc, 0.95 * km, -3)} renderOrder={3} />);
        }
      }
    }
  } else if (o.type === 'driveWindow') {
    const on = o.on ?? -1e9;
    if (pt < on - 1e-6) return null;
    const kin = eo((pt - on) / 0.25) * eo(o.age / 0.25);
    const kout = o.off != null ? 1 - eo((pt - o.off) / 0.3) : 1;
    const A = Pos(play, o.player, t);
    const T = o.target;
    const d: V2 = [T[0] - A[0], T[1] - A[1]];
    const LT = Math.hypot(d[0], d[1]) || 1;
    const u: V2 = [d[0] / LT, d[1] / LT];
    const ha = ((o.halfAngle ?? 26) * Math.PI) / 180;
    let free = Math.min(LT, o.maxLen ?? 5.0);
    for (const id of o.defenders) {
      const D = Pos(play, id, t);
      const v: V2 = [D[0] - A[0], D[1] - A[1]];
      const L = Math.hypot(v[0], v[1]);
      if (L < 1e-3) { free = 0; break; }
      const cos = (v[0] * u[0] + v[1] * u[1]) / L;
      // a defender counts when he stands in the cone (with a body-width allowance)
      const ang = Math.acos(clamp(cos, -1, 1)) - Math.atan2(o.body ?? 0.45, L);
      if (ang <= ha) free = Math.min(free, Math.max(0, L * cos - (o.body ?? 0.45)));
    }
    const s0 = 0.5;
    const len = Math.max(0, free - s0);
    const k = a * kin * kout * clamp(len / 0.6);
    if (k <= 0.004) return null;
    const pts: V2[] = [[A[0] + u[0] * s0, A[1] + u[1] * s0]];
    const N = 14;
    for (let i = 0; i <= N; i++) {
      const th = -ha + (2 * ha * i) / N;
      const c = Math.cos(th), s = Math.sin(th);
      const r = s0 + len;
      pts.push([A[0] + (u[0] * c - u[1] * s) * r, A[1] + (u[0] * s + u[1] * c) * r]);
    }
    const col = o.color ?? '#3DDC84';
    els.push(<mesh key="wf" geometry={fan(pts, 0.009)} material={mat(col, 0.3 * k, -3)} renderOrder={3} />);
    els.push(<mesh key="we" geometry={outline(pts, 0.08, 0.0098)} material={mat(col, 0.95 * k, -3)} renderOrder={3} />);
  }
  return <group>{els}</group>;
};
