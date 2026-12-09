// 2026-12-08 (The 1-3-1 Zone Explained, owner brief sec. 11-24, 60): reusable, opt-in zone-defence teaching overlays.
//
//   respMap    E2A DEFENSIVE RESPONSIBILITY MAP: one translucent, rounded floor area per defender with a floor-anchored
//              plated label. Areas are illustrative general responsibilities (not rigid territories): each is either a
//              fixed court rectangle `rect` [cx, cy, w, h] (engine metres) or follows its player (`follow`: centre = player
//              position + `offset`). Zones pop in one by one (`at` = overlay seconds), can be dimmed (`dim`) and fade out
//              individually (`out`). A zone may be drawn as a `band` (stadium) - e.g. the TAIL's baseline band - and may
//              carry `marks` (small corner markers) and `arrows` (dashed POTENTIAL moves from the player: possible
//              rotations, never drawn as if executed). Floor only, depth tested, polygon offset: players stay on top,
//              court lines stay visible through the fill.
//   trapZone   E2A DYNAMIC TRAP ZONE: a defensive 2-on-1 around the ball. A padded, smoothed hull of the REAL positions of
//              the ball handler + the trapping defenders (recomputed every frame, moves with them), red rings under the
//              trappers and a small white marker under the ball handler. Nothing is drawn before `on` (play time the trap
//              is actually set) unless `on` is omitted. `fadeAt` (play time) dissolves it (Trap Transfer: the old trap
//              fades while the ball travels, the new one appears on the catch).
//   laneDeny   PASSING LANE DENIAL: thin, low-opacity white dashed lines from the ball handler to possible receivers;
//              for each lane, when `by` (a defender) is within `reach` m of the segment, a small red marker sits on the
//              lane at his projection (the lane is CONTESTED, not declared impossible). Lanes draw in one by one.
// Deterministic (play time + overlay age only).
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt} from '../tactical/play.ts';
import {W3} from './Athlete';
import {textTex, yawAxes, floorQuad} from './telestration3d';

type V2 = [number, number];
export type RespZone = {
  id: string; player?: string; rect?: [number, number, number, number]; follow?: boolean; offset?: V2; w?: number; h?: number;
  color?: string; label?: string; labelAt?: V2; labelOffset?: V2; labelSize?: number; at?: number; out?: number; dim?: number;
  band?: boolean; radius?: number; marks?: V2[]; arrows?: V2[]; opacity?: number;
};
export type RespMapOv = {type: 'respMap'; zones: RespZone[]; yaw?: number; dimAt?: number; dimTo?: number};
export type TrapZoneOv = {type: 'trapZone'; ball: string; defenders: string[]; on?: number; fadeAt?: number; color?: string; pad?: number; marker?: boolean};
export type LaneDenyOv = {type: 'laneDeny'; /** ball handler (named `src` because `from`/`to` are the overlay timing keys) */ src: string; lanes: {to: string | V2; by?: string; reach?: number}[]; stagger?: number; color?: string; mark?: string};
export type RespOv = RespMapOv | TrapZoneOv | LaneDenyOv;

const RED = '#E5483A';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, map?: THREE.Texture) =>
  new THREE.MeshBasicMaterial({color, ...(map ? {map} : {}), transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
const poly = (pts: V2[], z: number) => {
  const g = new THREE.BufferGeometry();
  const c: V2 = [pts.reduce((s, q) => s + q[0], 0) / pts.length, pts.reduce((s, q) => s + q[1], 0) / pts.length];
  g.setAttribute('position', new THREE.Float32BufferAttribute([c, ...pts].flatMap((q) => W3([q[0], q[1], z])), 3));
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) idx.push(0, 1 + i, 1 + ((i + 1) % pts.length));
  g.setIndex(idx);
  return g;
};
const strip = (a: V2, b: V2, w: number, z: number) => {
  const d: V2 = [b[0] - a[0], b[1] - a[1]];
  const L = Math.hypot(d[0], d[1]) || 1;
  const n: V2 = [(-d[1] / L) * w * 0.5, (d[0] / L) * w * 0.5];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]], [a[0] - n[0], a[1] - n[1]]].flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};
const loop = (pts: V2[], w: number, z: number, col: string, op: number, key: string) =>
  pts.map((p, i) => <mesh key={`${key}${i}`} geometry={strip(p, pts[(i + 1) % pts.length], w, z)} material={mat(col, op)} />);
const rrect = (cx: number, cy: number, w: number, h: number, r: number): V2[] => {
  const R = Math.min(r, w / 2, h / 2);
  const out: V2[] = [];
  const corners: [number, number, number][] = [[cx + w / 2 - R, cy + h / 2 - R, 0], [cx - w / 2 + R, cy + h / 2 - R, 90], [cx - w / 2 + R, cy - h / 2 + R, 180], [cx + w / 2 - R, cy - h / 2 + R, 270]];
  for (const [x, y, a0] of corners) for (let k = 0; k <= 6; k++) { const a = ((a0 + (90 * k) / 6) * Math.PI) / 180; out.push([x + Math.cos(a) * R, y + Math.sin(a) * R]); }
  return out;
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
const chaikin = (p: V2[], it = 2): V2[] => {
  let q = p;
  for (let k = 0; k < it; k++) {
    const o: V2[] = [];
    for (let i = 0; i < q.length; i++) { const a = q[i], b = q[(i + 1) % q.length]; o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); }
    q = o;
  }
  return q;
};
const dashes = (a: V2, b: V2, dash: number, gap: number): [V2, V2][] => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const u: V2 = [(b[0] - a[0]) / (L || 1), (b[1] - a[1]) / (L || 1)];
  const out: [V2, V2][] = [];
  for (let s = 0; s < L; s += dash + gap) { const s1 = Math.min(L, s + dash); out.push([[a[0] + u[0] * s, a[1] + u[1] * s], [a[0] + u[0] * s1, a[1] + u[1] * s1]]); }
  return out;
};
const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], clamp(t, 0, play.duration)) as V2;
const ring = (r0: number, r1: number) => new THREE.RingGeometry(r0, r1, 56, 1);

const label = (text: string, c: V2, col: string, h: number, yaw: number, op: number, key: string) => {
  const t = textTex(text, col, true);
  const {right, up} = yawAxes(yaw);
  return <mesh key={key} geometry={floorQuad(c, right, up, h * t.aspect, h, 0.024)} material={mat('#FFFFFF', op, t.tex)} renderOrder={4} />;
};

export const Resp3D: React.FC<{play: Play; pt: number; o: RespOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = clamp(pt, 0, play.duration);
  const els: React.ReactNode[] = [];
  if (o.type === 'respMap') {
    const yaw = o.yaw ?? 0;
    const gdim = o.dimAt != null ? 1 - (1 - (o.dimTo ?? 0.35)) * eo((o.age - o.dimAt) / 0.4) : 1;
    o.zones.forEach((z, j) => {
      const kin = eo((o.age - (z.at ?? 0)) / 0.4);
      const kout = z.out != null ? 1 - eo((o.age - z.out) / 0.35) : 1;
      const k = a * kin * kout * gdim * (z.dim ?? 1);
      if (k <= 0.004) return;
      const col = z.color ?? '#5FC8F0';
      const pp = z.player ? Pos(play, z.player, t) : ([0, 0] as V2);
      let cx: number, cy: number, w: number, h: number;
      if (z.rect && !z.follow) [cx, cy, w, h] = z.rect;
      else { cx = pp[0] + (z.offset?.[0] ?? 0); cy = pp[1] + (z.offset?.[1] ?? 0); w = z.w ?? 3; h = z.h ?? 2.4; }
      const pop = 0.9 + 0.1 * eo((o.age - (z.at ?? 0)) / 0.35);
      w *= pop; h *= pop;
      const shape = rrect(cx, cy, w, h, z.band ? Math.min(w, h) / 2 : z.radius ?? 0.45);
      els.push(<mesh key={`f${j}`} geometry={poly(shape, 0.006 + 0.0004 * j)} material={mat(col, (z.opacity ?? 0.2) * k)} />);
      els.push(...loop(shape, 0.07, 0.007 + 0.0004 * j, col, 0.85 * k, `e${j}_`));
      (z.marks ?? []).forEach((m, q) => {
        els.push(<mesh key={`m${j}${q}`} position={W3([m[0], m[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} geometry={ring(0.26, 0.36)} material={mat(col, 0.95 * k)} />);
        els.push(<mesh key={`mf${j}${q}`} position={W3([m[0], m[1], 0.011])} rotation={[-Math.PI / 2, 0, 0]} geometry={new THREE.CircleGeometry(0.26, 32)} material={mat(col, 0.3 * k)} />);
      });
      (z.arrows ?? []).forEach((e, q) => {
        const grow = eo((o.age - (z.at ?? 0) - 0.35 - 0.2 * q) / 0.5);
        if (grow <= 0) return;
        const s: V2 = [pp[0], pp[1]];
        const d: V2 = [e[0] - s[0], e[1] - s[1]];
        const L = Math.hypot(d[0], d[1]) || 1;
        const s0: V2 = [s[0] + (d[0] / L) * 0.55, s[1] + (d[1] / L) * 0.55];
        const tip: V2 = [s0[0] + (e[0] - s0[0]) * grow, s0[1] + (e[1] - s0[1]) * grow];
        dashes(s0, tip, 0.32, 0.2).forEach(([p0, p1], r) => els.push(<mesh key={`a${j}${q}${r}`} geometry={strip(p0, p1, 0.08, 0.013)} material={mat(col, 0.9 * k)} />));
        if (grow > 0.95) {
          const u: V2 = [d[0] / L, d[1] / L], n: V2 = [-u[1], u[0]];
          const hd: V2[] = [[tip[0] + u[0] * 0.3, tip[1] + u[1] * 0.3], [tip[0] - u[0] * 0.15 + n[0] * 0.24, tip[1] - u[1] * 0.15 + n[1] * 0.24], [tip[0] - u[0] * 0.15 - n[0] * 0.24, tip[1] - u[1] * 0.15 - n[1] * 0.24]];
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', new THREE.Float32BufferAttribute(hd.flatMap((q2) => W3([q2[0], q2[1], 0.013])), 3));
          g.setIndex([0, 1, 2]);
          els.push(<mesh key={`ah${j}${q}`} geometry={g} material={mat(col, 0.95 * k)} />);
        }
      });
      if (z.label) {
        const lc: V2 = z.labelAt ?? [cx + (z.labelOffset?.[0] ?? 0), cy + (z.labelOffset?.[1] ?? -(h / 2) + 0.05)];
        els.push(label(z.label, lc, col, z.labelSize ?? 0.55, yaw, Math.min(1, k * 1.2), `l${j}`));
      }
    });
  } else if (o.type === 'trapZone') {
    const on = o.on ?? -1e9;
    if (pt < on - 1e-6) return null;
    const kin = eo((pt - on) / 0.3) * eo(o.age / 0.25);
    const kout = o.fadeAt != null ? 1 - eo((pt - o.fadeAt) / 0.35) : 1;
    const k = a * kin * kout;
    if (k <= 0.004) return null;
    const col = o.color ?? RED;
    const B = Pos(play, o.ball, t);
    const Ds = o.defenders.map((id) => Pos(play, id, t));
    const pad = o.pad ?? 0.75;
    const ringPts: V2[] = [];
    [B, ...Ds].forEach((p) => { for (let q = 0; q < 16; q++) { const th = (q / 16) * Math.PI * 2; ringPts.push([p[0] + Math.cos(th) * pad, p[1] + Math.sin(th) * pad]); } });
    const h = chaikin(hull2(ringPts), 2);
    els.push(<mesh key="tf" geometry={poly(h, 0.006)} material={mat(col, 0.26 * k)} />);
    els.push(...loop(h, 0.08, 0.007, col, 0.9 * k, 'te'));
    Ds.forEach((p, j) => els.push(<mesh key={`td${j}`} position={W3([p[0], p[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} geometry={ring(0.42, 0.52)} material={mat(col, 0.95 * k)} />));
    if (o.marker !== false) els.push(<mesh key="tb" position={W3([B[0], B[1], 0.013])} rotation={[-Math.PI / 2, 0, 0]} geometry={ring(0.3, 0.37)} material={mat('#FFFFFF', 0.9 * k)} />);
  } else if (o.type === 'laneDeny') {
    const s = Pos(play, o.src, t);
    const col = o.color ?? '#FFFFFF';
    o.lanes.forEach((ln, j) => {
      const grow = eo((o.age - (o.stagger ?? 0.18) * j) / 0.4);
      if (grow <= 0.004) return;
      const e = typeof ln.to === 'string' ? Pos(play, ln.to, t) : ln.to;
      const d: V2 = [e[0] - s[0], e[1] - s[1]];
      const L = Math.hypot(d[0], d[1]) || 1;
      const u: V2 = [d[0] / L, d[1] / L];
      const a0: V2 = [s[0] + u[0] * 0.55, s[1] + u[1] * 0.55];
      const a1: V2 = [e[0] - u[0] * 0.55, e[1] - u[1] * 0.55];
      const tip: V2 = [a0[0] + (a1[0] - a0[0]) * grow, a0[1] + (a1[1] - a0[1]) * grow];
      dashes(a0, tip, 0.3, 0.22).forEach(([p0, p1], r) => els.push(<mesh key={`l${j}${r}`} geometry={strip(p0, p1, 0.06, 0.014)} material={mat(col, 0.55 * a)} />));
      if (ln.by && grow > 0.9) {
        const p = Pos(play, ln.by, t);
        const f = clamp(((p[0] - s[0]) * u[0] + (p[1] - s[1]) * u[1]) / L, 0.08, 0.92);
        const q: V2 = [s[0] + d[0] * f, s[1] + d[1] * f];
        const dd = Math.hypot(p[0] - q[0], p[1] - q[1]);
        if (dd <= (ln.reach ?? 1.4)) {
          const km = a * eo((o.age - (o.stagger ?? 0.18) * j - 0.4) / 0.25);
          els.push(<mesh key={`mk${j}`} position={W3([q[0], q[1], 0.016])} rotation={[-Math.PI / 2, 0, 0]} geometry={new THREE.CircleGeometry(0.27, 32)} material={mat(RED, 0.9 * km)} />);
          const n: V2 = [0.15, 0.15], m: V2 = [0.15, -0.15];
          els.push(<mesh key={`x1${j}`} geometry={strip([q[0] - n[0], q[1] - n[1]], [q[0] + n[0], q[1] + n[1]], 0.06, 0.017)} material={mat('#FFFFFF', 0.95 * km)} />);
          els.push(<mesh key={`x2${j}`} geometry={strip([q[0] - m[0], q[1] - m[1]], [q[0] + m[0], q[1] + m[1]], 0.06, 0.017)} material={mat('#FFFFFF', 0.95 * km)} />);
        }
      }
    });
  }
  return <group>{els}</group>;
};
