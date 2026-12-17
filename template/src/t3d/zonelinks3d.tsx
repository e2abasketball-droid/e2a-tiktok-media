// E2A 3D engine — CONNECTED DEFENSIVE STRUCTURE + minimal zone-teaching graphics (2026-12-07, "How the 2-3 Zone Really
// Works", owner brief sec. 21-27). All opt-in overlay types; nothing else in the engine changes.
//
//   zoneLinks    thin floor lines between defenders (e.g. X1-X2 and X3-X5-X4), recomputed EVERY FRAME from the players'
//                real play positions: the structure stretches, shifts and re-shapes exactly with the bodies. Each line
//                stops `gap` m short of each player (never under the feet, never through a body), lifted 12 mm, depth
//                tested, polygon-offset (no z-fighting). Optional secondary links (thinner, dimmer) and an optional very
//                light hull fill over the five defenders (illustrative only).
//   activeRing   ONE small floor ring under the defender who is directly responsible for the ball. `keys` = [play time,
//                player]: on a key the ring fades out under the previous defender and fades in under the new one
//                (Defensive Responsibility Transfer). Follows the real feet position.
//   passDash     white dashed floor line from passer to receiver, drawn progressively under the ball during the flight
//                (release t0 -> catch t1, play time), removed `hold` s after the catch. Nothing persists.
//   sideTint     ball side / weak side: a very light gold wash on the ball half, a light dim on the weak half (players stay
//                fully visible: floor only), plus the court's long axis as a thin line.
// V2 (2026-12-07, "How the 2-3 Zone Really Works" V2, all opt-in):
//   zoneLinks.hull  very light fill of the convex hull of the linked defenders, recomputed every frame (ball-side
//                compression: the shape visibly leans to the ball and back).
//   prevMarks    Previous Position Tracking: small translucent rings where the listed defenders stood at play time `at`,
//                and short progressive arrows from there to where they are now; gone after `t1` (+fade).
//   groupBand    soft translucent band with round ends along a chain of players (e.g. X1-X2 = "2 up top").
//   protect      Interior protection (educational, not coverage): a soft disc at the centroid of `ids` (the middle) and/or a
//                thin ring around the rim area; low opacity, floor only, never hides legs.
//   ballTrack    Passing Ball Tracker: during each pass a small ring under the REAL ball's floor projection and a short dashed
//                trail behind it (never ahead of the ball); removed on the catch.
// Deterministic (play time + overlay age only).
import React from 'react';
import * as THREE from 'three';
import type {V2} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {posAt, rawBallAt} from '../tactical/play.ts';
import {W3} from './Athlete';

export type ZoneLinksOv = {
  type: 'zoneLinks';
  /** primary chains, e.g. [['X1', 'X2'], ['X3', 'X5', 'X4']] */
  chains: string[][];
  /** secondary single links, e.g. [['X1', 'X3'], ['X2', 'X4']] (thinner, dimmer) */
  links2?: [string, string][];
  /** ids of a translucent hull fill (illustrative), e.g. ['X1', 'X2', 'X4', 'X5', 'X3'] in polygon order */
  fill?: string[];
  fillOpacity?: number;
  color?: string;
  width?: number;
  gap?: number;
  opacity?: number;
  /** glow nodes under the linked defenders (small discs) */
  nodes?: boolean;
  /** V2: fill the convex hull of all linked defenders (opacity = hullOpacity) */
  hull?: boolean;
  hullOpacity?: number;
};
export type PrevMarksOv = {type: 'prevMarks'; ids: string[]; at: number; t1: number; color?: string; arrows?: boolean; minMove?: number};
export type GroupBandOv = {type: 'groupBand'; ids: string[]; color?: string; w?: number; opacity?: number};
export type ProtectOv = {type: 'protect'; ids?: string[]; r?: number; rim?: boolean; rimR?: number; color?: string; opacity?: number};
export type BallTrackOv = {type: 'ballTrack'; passes: [number, number][]; color?: string};
export type ActiveRingOv = {type: 'activeRing'; keys: [number, string][]; color?: string; r?: number; fade?: number};
export type PassDashOv = {type: 'passDash'; src: string; dst: string; t0: number; t1: number; hold?: number; color?: string};
export type SideTintOv = {type: 'sideTint'; side: 1 | -1; tint?: number; dim?: number; axis?: boolean; color?: string};
export type ZoneTeachOv = ZoneLinksOv | ActiveRingOv | PassDashOv | SideTintOv | PrevMarksOv | GroupBandOv | ProtectOv | BallTrackOv;

const GOLD = '#C9A24D';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const sm = (x: number) => { const u = clamp(x); return u * u * (3 - 2 * u); };
const mat = (color: string, opacity: number, add = false) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    ...(add ? {blending: THREE.AdditiveBlending} : {}), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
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
  const P = [c, ...pts].flatMap((q) => W3([q[0], q[1], z]));
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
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
const tri = (a: V2, b: V2, c: V2, z: number) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([a, b, c].flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2]);
  return g;
};

const Pos = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t)));

export const ZoneTeach3D: React.FC<{play: Play; pt: number; o: ZoneTeachOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = Math.max(0, Math.min(play.duration, pt));
  switch (o.type) {
    case 'zoneLinks': {
      const col = o.color ?? GOLD;
      const w = o.width ?? 0.075, gap = o.gap ?? 0.5;
      const k = a * (o.opacity ?? 1) * eo(o.age / 0.35);
      if (k <= 0.004) return null;
      const els: React.ReactNode[] = [];
      const seg = (A: V2, B: V2, ww: number, op: number, key: string) => {
        const d: V2 = [B[0] - A[0], B[1] - A[1]];
        const L = Math.hypot(d[0], d[1]);
        if (L < 2 * gap + 0.15) return;
        const u: V2 = [d[0] / L, d[1] / L];
        // the line grows from the middle on entry (age) so it reads as "connecting"
        const grow = eo(o.age / 0.45);
        const half = (L / 2 - gap) * grow;
        const m: V2 = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
        els.push(<mesh key={key} geometry={strip([m[0] - u[0] * half, m[1] - u[1] * half], [m[0] + u[0] * half, m[1] + u[1] * half], ww, 0.013)} material={mat(col, op)} />);
      };
      o.chains.forEach((ch, ci) => ch.slice(1).forEach((id, j) => seg(Pos(play, ch[j], t), Pos(play, id, t), w, 0.92 * k, `c${ci}-${j}`)));
      (o.links2 ?? []).forEach(([p, q], j) => seg(Pos(play, p, t), Pos(play, q, t), w * 0.55, 0.42 * k, `l${j}`));
      if (o.fill && o.fill.length >= 3) {
        const pts = o.fill.map((id) => Pos(play, id, t));
        els.push(<mesh key="fill" geometry={poly(pts, 0.009)} material={mat(col, (o.fillOpacity ?? 0.07) * k)} />);
      }
      if (o.hull) {
        const ids = Array.from(new Set(o.chains.flat()));
        const H = hull2(ids.map((id) => Pos(play, id, t)));
        if (H.length >= 3) els.push(<mesh key="hull" geometry={poly(H, 0.008)} material={mat(col, (o.hullOpacity ?? 0.08) * k)} />);
      }
      if (o.nodes) {
        const ids = Array.from(new Set(o.chains.flat()));
        ids.forEach((id) => {
          const p = Pos(play, id, t);
          els.push(<mesh key={`n${id}`} position={W3([p[0], p[1], 0.011])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.36, 0.42)} material={mat(col, 0.55 * k)} />);
        });
      }
      return <group>{els}</group>;
    }
    case 'activeRing': {
      const col = o.color ?? GOLD;
      const r = o.r ?? 0.55, fade = o.fade ?? 0.3;
      const ks = [...o.keys].sort((x, y) => x[0] - y[0]);
      const els: React.ReactNode[] = [];
      ks.forEach(([t0, id], i) => {
        const t1 = i + 1 < ks.length ? ks[i + 1][0] : Infinity;
        const inK = sm((t - t0) / fade);
        const outK = 1 - sm((t - t1) / fade);
        const op = Math.min(inK, outK) * a;
        if (op <= 0.004 || !id) return;
        const p = Pos(play, id, t);
        const pop = 1 + 0.12 * Math.sin(Math.PI * clamp((t - t0) / 0.35));
        els.push(
          <group key={i} position={W3([p[0], p[1], 0.014])} rotation={[-Math.PI / 2, 0, 0]} scale={pop}>
            <mesh geometry={annulus(r - 0.055, r)} material={mat(col, 0.95 * op)} />
            <mesh geometry={annulus(r * 0.55, r - 0.055)} material={mat(col, 0.13 * op)} />
          </group>,
        );
      });
      return <group>{els}</group>;
    }
    case 'passDash': {
      const col = o.color ?? '#FFFFFF';
      const hold = o.hold ?? 0.25;
      if (t < o.t0 - 0.02 || t > o.t1 + hold + 0.3) return null;
      const A = Pos(play, o.src, o.t0), B = Pos(play, o.dst, o.t1);
      const d: V2 = [B[0] - A[0], B[1] - A[1]];
      const L = Math.hypot(d[0], d[1]) || 1;
      const u: V2 = [d[0] / L, d[1] / L];
      const s0 = 0.45, s1 = L - 0.45;
      const head = s0 + (s1 - s0) * clamp((t - o.t0) / Math.max(0.05, o.t1 - o.t0));
      const out = 1 - sm((t - o.t1 - hold) / 0.3);
      const op = 0.9 * a * out;
      if (op <= 0.004) return null;
      const els: React.ReactNode[] = [];
      const dash = 0.32, gapL = 0.2;
      for (let s = s0, j = 0; s < head; s += dash + gapL, j++) {
        const e = Math.min(head, s + dash);
        els.push(<mesh key={j} geometry={strip([A[0] + u[0] * s, A[1] + u[1] * s], [A[0] + u[0] * e, A[1] + u[1] * e], 0.07, 0.016)} material={mat(col, op)} />);
      }
      return <group>{els}</group>;
    }
    case 'sideTint': {
      const k = a * eo(o.age / 0.4);
      if (k <= 0.004) return null;
      const s = o.side;
      const x0 = 0, x1 = 7.5 * s, xw = -7.5 * s;
      const els: React.ReactNode[] = [
        <mesh key="ball" geometry={quad([[x0, 0, 0.006], [x1, 0, 0.006], [x1, 15.5, 0.006], [x0, 15.5, 0.006]])} material={mat(o.color ?? GOLD, (o.tint ?? 0.07) * k)} />,
        <mesh key="weak" geometry={quad([[x0, 0, 0.006], [xw, 0, 0.006], [xw, 15.5, 0.006], [x0, 15.5, 0.006]])} material={mat('#06101F', (o.dim ?? 0.16) * k)} />,
      ];
      if (o.axis !== false) els.push(<mesh key="ax" geometry={strip([0, 0.05], [0, 15.5], 0.05, 0.012)} material={mat('#FFFFFF', 0.55 * k)} />);
      return <group>{els}</group>;
    }
    case 'prevMarks': {
      const col = o.color ?? '#FFFFFF';
      const fin = sm((t - o.at) / 0.15), fout = 1 - sm((t - o.t1) / 0.35);
      const k = a * Math.min(fin, fout);
      if (k <= 0.004 || t < o.at - 0.02) return null;
      const els: React.ReactNode[] = [];
      o.ids.forEach((id) => {
        const A = Pos(play, id, o.at), B = Pos(play, id, t);
        els.push(<mesh key={`m${id}`} position={W3([A[0], A[1], 0.012])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.3, 0.37)} material={mat(col, 0.55 * k)} />);
        els.push(<mesh key={`d${id}`} position={W3([A[0], A[1], 0.011])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(0.3)} material={mat(col, 0.1 * k)} />);
        if (o.arrows === false) return;
        const d: V2 = [B[0] - A[0], B[1] - A[1]];
        const L = Math.hypot(d[0], d[1]);
        if (L < (o.minMove ?? 0.45)) return;
        const u: V2 = [d[0] / L, d[1] / L], n: V2 = [-u[1], u[0]];
        const s0 = 0.42, s1 = L - 0.5;
        if (s1 - s0 < 0.12) return;
        const P0: V2 = [A[0] + u[0] * s0, A[1] + u[1] * s0], P1: V2 = [A[0] + u[0] * s1, A[1] + u[1] * s1];
        els.push(<mesh key={`a${id}`} geometry={strip(P0, P1, 0.06, 0.015)} material={mat(col, 0.8 * k)} />);
        const hw = 0.16, hl = 0.24;
        els.push(<mesh key={`h${id}`} geometry={tri([P1[0] + u[0] * hl, P1[1] + u[1] * hl], [P1[0] + n[0] * hw, P1[1] + n[1] * hw], [P1[0] - n[0] * hw, P1[1] - n[1] * hw], 0.015)} material={mat(col, 0.8 * k)} />);
      });
      return <group>{els}</group>;
    }
    case 'groupBand': {
      const col = o.color ?? GOLD;
      const k = a * (o.opacity ?? 0.2) * eo(o.age / 0.35);
      if (k <= 0.004) return null;
      const w = o.w ?? 1.25;
      const P = o.ids.map((id) => Pos(play, id, t));
      const els: React.ReactNode[] = [];
      P.slice(1).forEach((B, j) => els.push(<mesh key={`s${j}`} geometry={strip(P[j], B, w, 0.007)} material={mat(col, k)} />));
      P.forEach((q, j) => els.push(<mesh key={`c${j}`} position={W3([q[0], q[1], 0.007])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(w / 2)} material={mat(col, k)} />));
      return <group>{els}</group>;
    }
    case 'protect': {
      const col = o.color ?? GOLD;
      const k = a * (o.opacity ?? 1) * eo(o.age / 0.4);
      if (k <= 0.004) return null;
      const els: React.ReactNode[] = [];
      if (o.ids && o.ids.length) {
        const P = o.ids.map((id) => Pos(play, id, t));
        const c: V2 = [P.reduce((s2, q) => s2 + q[0], 0) / P.length, P.reduce((s2, q) => s2 + q[1], 0) / P.length];
        const r = o.r ?? 1.3;
        els.push(<mesh key="mid" position={W3([c[0], c[1], 0.006])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(r)} material={mat(col, 0.17 * k)} />);
        els.push(<mesh key="mid2" position={W3([c[0], c[1], 0.0065])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(r * 0.6)} material={mat(col, 0.12 * k)} />);
        els.push(<mesh key="midr" position={W3([c[0], c[1], 0.007])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(r - 0.06, r)} material={mat(col, 0.75 * k)} />);
      }
      if (o.rim !== false) {
        const R = o.rimR ?? 1.4;
        els.push(<mesh key="rim" position={W3([0, 1.575, 0.007])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(R - 0.07, R)} material={mat(col, 0.85 * k)} />);
        els.push(<mesh key="rimf" position={W3([0, 1.575, 0.006])} rotation={[-Math.PI / 2, 0, 0]} geometry={disc(R - 0.07)} material={mat(col, 0.15 * k)} />);
      }
      return <group>{els}</group>;
    }
    case 'ballTrack': {
      const col = o.color ?? '#FFFFFF';
      const els: React.ReactNode[] = [];
      o.passes.forEach(([t0, t1], j) => {
        if (t < t0 - 0.01 || t > t1 + 0.25) return;
        const out = 1 - sm((t - t1) / 0.2);
        const op = a * out;
        if (op <= 0.004) return;
        const b = rawBallAt(play, Math.min(t, t1)).pos;
        const s0 = rawBallAt(play, t0).pos;
        els.push(<mesh key={`r${j}`} position={W3([b[0], b[1], 0.016])} rotation={[-Math.PI / 2, 0, 0]} geometry={annulus(0.2, 0.26)} material={mat(col, 0.9 * op)} />);
        // dashed trail BEHIND the ball, last 3.5 m only
        const d: V2 = [b[0] - s0[0], b[1] - s0[1]];
        const L = Math.hypot(d[0], d[1]);
        if (L < 0.6) return;
        const u: V2 = [d[0] / L, d[1] / L];
        const end = L - 0.32, start = Math.max(0.3, end - 3.5);
        for (let q = end, i = 0; q > start; q -= 0.42, i++) {
          const e = Math.max(start, q - 0.24);
          const fade = 1 - (end - q) / 3.6;
          els.push(<mesh key={`t${j}-${i}`} geometry={strip([s0[0] + u[0] * e, s0[1] + u[1] * e], [s0[0] + u[0] * q, s0[1] + u[1] * q], 0.06, 0.016)} material={mat(col, 0.75 * op * fade)} />);
        }
      });
      return <group>{els}</group>;
    }
  }
  return null;
};
