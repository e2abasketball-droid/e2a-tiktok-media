// E2A 3D engine — E2A LEARN VIZ-LAB overlays (2026-12-20, V004 workstream 05). OPT-IN ov3 types; no existing type or
// default changes. Each one is a pure function of the play (tracks + ball events) and play time `pt` (+ overlay age for
// the fade-in): no Date.now, no state, no hand-placed shapes. Floor graphics are depth-tested (players occlude them),
// depthWrite off, polygonOffset against z-fighting, lifted 8-16 mm (same material recipe as coverage3d.tsx).
//
//  {type:'vzField', mode:'open'|'occupancy', team?:'O', t0?:playT, cell?:0.75, area?:[x0,y0,x1,y1], cap?:4, color?}
//      open      = SPACING HEATMAP: each floor cell lit by its live distance to the nearest defender (open space)
//      occupancy = COURT OCCUPANCY: seconds the team spent in each cell from play time t0 to now (10 Hz accumulation)
//  {type:'vzLane', src:'O1', dst:'O4'|[x,y], defenders?:[...], thr?:1.0, w?:0.35, label?:true, labelYaw?:0}
//      PASSING / DRIVING LANE: floor strip src -> dst (player or court point); gold while the closest defender is farther
//      than `thr` m from the segment (ends excluded), coral when closed; optional live clearance label in metres.
//  {type:'vzVectors', ids:['X1',...], pairs?:{X1:'O1'}, cone?:150, len?:1.3}
//      DEFENSIVE ATTENTION (ball-you-man): from each defender a gold arrow to the ball and a white arrow to his man;
//      coral when the angle between them exceeds `cone` (he cannot keep both in view). Assignment geometry, not eyes.
//  {type:'vzAngle', at:'O5', user:'O1', t0:playT, t1:playT, label?:true, labelYaw?:0}
//      SCREEN ANGLE: the cutter's approach and exit headings through the screen (closest approach = the hit) drawn from
//      the hit point, the arc between them and the turn in degrees.
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../tactical/play.ts';
import {posAt, sample} from '../tactical/play.ts';
import {W3} from './Athlete';
import {band} from './coverage3d';
import {floorQuad, textTex, yawAxes} from './telestration3d';

type V2 = [number, number];
export type VzFieldOv = {type: 'vzField'; mode: 'open' | 'occupancy'; team?: string; defenders?: string[]; t0?: number; cell?: number; area?: [number, number, number, number]; cap?: number; color?: string};
export type VzLaneOv = {type: 'vzLane'; src: string; dst: string | V2; defenders?: string[]; thr?: number; w?: number; label?: boolean; labelYaw?: number};
export type VzVectorsOv = {type: 'vzVectors'; ids: string[]; pairs?: Record<string, string>; cone?: number; len?: number};
export type VzAngleOv = {type: 'vzAngle'; at: string; user: string; t0: number; t1: number; label?: boolean; labelYaw?: number};
export type VizLabOv = VzFieldOv | VzLaneOv | VzVectorsOv | VzAngleOv;

const GOLD = '#FFC447', CORAL = '#F06A55', WHITE = '#F4EBDD', NAVY = '#13284D';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, map?: THREE.Texture) =>
  new THREE.MeshBasicMaterial({color, ...(map ? {map} : {}), transparent: true, opacity: clamp(opacity), depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
const P = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], clamp(t, 0, play.duration)) as V2;
const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const segDist = (p: V2, a: V2, b: V2): [number, number] => {
  const v: V2 = [b[0] - a[0], b[1] - a[1]];
  const u = clamp(((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / Math.max(1e-9, v[0] * v[0] + v[1] * v[1]));
  return [dist(p, [a[0] + u * v[0], a[1] + u * v[1]]), u];
};
const teamIds = (play: Play, team: string) => Object.keys(play.tracks).filter((q) => (play.players?.find((p) => p.id === q)?.team ?? q[0]) === team);

/** one merged geometry of axis-aligned floor cells (x0, y0, size, alpha) with per-vertex alpha */
const cells = (cs: [number, number, number, number][], z: number, color: string) => {
  const col = new THREE.Color(color);
  const pos: number[] = [], cl: number[] = [], idx: number[] = [];
  cs.forEach(([x, y, s, al], k) => {
    const g = 0.04; // thin gap: reads as a measured grid, not a blur
    pos.push(...W3([x + g, y + g, z]), ...W3([x + s - g, y + g, z]), ...W3([x + s - g, y + s - g, z]), ...W3([x + g, y + s - g, z]));
    for (let i = 0; i < 4; i++) cl.push(col.r, col.g, col.b, al);
    idx.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(cl, 4));
  geo.setIndex(idx);
  return geo;
};
const vmat = (opacity: number) =>
  new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, opacity: clamp(opacity), depthWrite: false, toneMapped: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});

const head = (tip: V2, dir: V2, size: number, z: number) => {
  const L = Math.hypot(dir[0], dir[1]) || 1;
  const d: V2 = [dir[0] / L, dir[1] / L];
  const n: V2 = [-d[1], d[0]];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([
    ...W3([tip[0] + d[0] * size * 0.5, tip[1] + d[1] * size * 0.5, z]),
    ...W3([tip[0] - d[0] * size * 0.5 + n[0] * size * 0.5, tip[1] - d[1] * size * 0.5 + n[1] * size * 0.5, z]),
    ...W3([tip[0] - d[0] * size * 0.5 - n[0] * size * 0.5, tip[1] - d[1] * size * 0.5 - n[1] * size * 0.5, z])], 3));
  return g;
};

const Label: React.FC<{c: V2; text: string; yaw: number; color: string; a: number; size?: number; z?: number}> = ({c, text, yaw, color, a, size = 0.42, z = 0.016}) => {
  const {right, up} = yawAxes(yaw);
  const t = textTex(text, '#FFFFFF', false);
  return (
    <group>
      <mesh geometry={floorQuad(c, right, up, size * t.aspect * 1.04 + 0.16, size * 1.3, z)} material={mat(NAVY, 0.6 * a)} />
      <mesh geometry={floorQuad(c, right, up, size * t.aspect, size, z + 0.0005)} material={mat(color, 0.95 * a, t.tex)} />
    </group>
  );
};

export const VizLab3D: React.FC<{play: Play; pt: number; o: VizLabOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = clamp(pt, 0, play.duration);
  const k = a * eo(o.age / 0.3);
  const els: React.ReactNode[] = [];
  switch (o.type) {
    case 'vzField': {
      const [x0, y0, x1, y1] = o.area ?? [-7.5, 0, 7.5, 10.5];
      const s = o.cell ?? (o.mode === 'open' ? 0.75 : 1.0);
      const nx = Math.round((x1 - x0) / s), ny = Math.round((y1 - y0) / s);
      const cs: [number, number, number, number][] = [];
      if (o.mode === 'open') {
        const D = (o.defenders ?? teamIds(play, (o.team ?? 'O') === 'O' ? 'X' : 'O')).map((q) => P(play, q, t));
        const cap = o.cap ?? 4;
        for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
          const c: V2 = [x0 + (i + 0.5) * s, y0 + (j + 0.5) * s];
          const u = Math.min(cap, ...D.map((d) => dist(c, d))) / cap;
          // only real pockets (> 55 % of the cap, 2.2 m by default) so the floor is not washed over
          if (u > 0.55) cs.push([x0 + i * s, y0 + j * s, s, 0.42 * (u - 0.55) / 0.45]);
        }
      } else {
        const ids = teamIds(play, o.team ?? 'O');
        const g = new Array(nx * ny).fill(0);
        const t0 = o.t0 ?? 0;
        for (let tt = t0; tt <= t + 1e-6; tt += 0.1) for (const q of ids) {
          const p = P(play, q, tt);
          const i = Math.floor((p[0] - x0) / s), j = Math.floor((p[1] - y0) / s);
          if (i >= 0 && i < nx && j >= 0 && j < ny) g[j * nx + i] += 0.1;
        }
        const mx = Math.max(0.3, ...g);
        g.forEach((v, n) => { if (v > 0.05) cs.push([x0 + (n % nx) * s, y0 + Math.floor(n / nx) * s, s, 0.2 + 0.6 * Math.sqrt(v / mx)]); });
      }
      if (cs.length) els.push(<mesh key="f" geometry={cells(cs, 0.008, o.color ?? GOLD)} material={vmat(k)} />);
      break;
    }
    case 'vzLane': {
      const p = P(play, o.src, t);
      const q: V2 = typeof o.dst === 'string' ? P(play, o.dst, t) : o.dst;
      const D = o.defenders ?? teamIds(play, (play.players?.find((x) => x.id === o.src)?.team ?? o.src[0]) === 'O' ? 'X' : 'O');
      let clear = Infinity;
      for (const d of D) {
        const [dd, u] = segDist(P(play, d, t), p, q);
        if (u > 0.15 && u < (typeof o.dst === 'string' ? 0.85 : 1.0) && dd < clear) clear = dd;
      }
      const open = clear >= (o.thr ?? 1.0);
      const col = open ? GOLD : CORAL;
      const L = dist(p, q);
      if (L < 0.5) break;
      const grow = eo(o.age / 0.35);
      const e: V2 = [p[0] + (q[0] - p[0]) * grow, p[1] + (q[1] - p[1]) * grow];
      const w = o.w ?? 0.35;
      els.push(<mesh key="b" geometry={band([p, e], w * 2, 0.009, false)} material={mat(col, 0.22 * k)} />);
      els.push(<mesh key="l" geometry={band([p, e], 0.06, 0.0095, false)} material={mat(col, 0.9 * k)} />);
      els.push(<mesh key="h" geometry={head(e, [q[0] - p[0], q[1] - p[1]], 0.42, 0.0098)} material={mat(col, 0.9 * k)} />);
      if (o.label && Number.isFinite(clear)) {
        const m: V2 = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
        els.push(<Label key="t" c={m} text={`${clear.toFixed(1)} m`} yaw={o.labelYaw ?? 0} color={col === GOLD ? '#FFE2A0' : '#FFD2CA'} a={k * grow} size={0.38} />);
      }
      break;
    }
    case 'vzVectors': {
      const ball = sample(play, t).ball.pos;
      const b: V2 = [ball[0], ball[1]];
      const len = o.len ?? 1.3;
      for (const d of o.ids) {
        if (!play.tracks[d]) continue;
        const p = P(play, d, t);
        const ub: V2 = [b[0] - p[0], b[1] - p[1]];
        const Lb = Math.hypot(ub[0], ub[1]);
        const man = o.pairs?.[d];
        let ang = 0;
        if (man && play.tracks[man]) {
          const m = P(play, man, t);
          const um: V2 = [m[0] - p[0], m[1] - p[1]];
          const Lm = Math.hypot(um[0], um[1]);
          if (Lm > 0.3 && Lb > 0.3) ang = (Math.acos(clamp((ub[0] * um[0] + ub[1] * um[1]) / (Lb * Lm), -1, 1)) * 180) / Math.PI;
          const lost = ang > (o.cone ?? 150);
          if (Lm > 0.3) {
            const tip: V2 = [p[0] + (um[0] / Lm) * len * 0.8, p[1] + (um[1] / Lm) * len * 0.8];
            els.push(<mesh key={`m${d}`} geometry={band([p, tip], 0.05, 0.012, false)} material={mat(lost ? CORAL : WHITE, 0.85 * k)} />);
            els.push(<mesh key={`mh${d}`} geometry={head(tip, um, 0.3, 0.0122)} material={mat(lost ? CORAL : WHITE, 0.85 * k)} />);
          }
        }
        if (Lb > 0.3) {
          const tip: V2 = [p[0] + (ub[0] / Lb) * len, p[1] + (ub[1] / Lb) * len];
          els.push(<mesh key={`b${d}`} geometry={band([p, tip], 0.065, 0.0125, false)} material={mat(GOLD, 0.95 * k)} />);
          els.push(<mesh key={`bh${d}`} geometry={head(tip, ub, 0.34, 0.0127)} material={mat(GOLD, 0.95 * k)} />);
        }
      }
      break;
    }
    case 'vzAngle': {
      // closest approach of the user to the screener inside [t0, t1] = the hit
      let tm = o.t0, dm = Infinity;
      for (let tt = o.t0; tt <= o.t1 + 1e-6; tt += 1 / 30) {
        const d = dist(P(play, o.user, tt), P(play, o.at, tt));
        if (d < dm) { dm = d; tm = tt; }
      }
      const a0 = P(play, o.user, o.t0), am = P(play, o.user, tm), a1 = P(play, o.user, o.t1);
      const app: V2 = [am[0] - a0[0], am[1] - a0[1]], ext: V2 = [a1[0] - am[0], a1[1] - am[1]];
      const La = Math.hypot(app[0], app[1]), Le = Math.hypot(ext[0], ext[1]);
      if (La < 0.3 || Le < 0.3) break;
      const R = 1.6;
      const show = clamp((t - o.t0) / Math.max(0.2, tm - o.t0));       // the rays grow as the cutter reaches the hit
      const back: V2 = [am[0] - (app[0] / La) * R * show, am[1] - (app[1] / La) * R * show];
      const fwd: V2 = [am[0] + (ext[0] / Le) * R * show, am[1] + (ext[1] / Le) * R * show];
      els.push(<mesh key="ra" geometry={band([back, am], 0.05, 0.012, false)} material={mat(WHITE, 0.8 * k)} />);
      els.push(<mesh key="re" geometry={band([am, fwd], 0.07, 0.0122, false)} material={mat(GOLD, 0.95 * k)} />);
      if (show > 0.2) els.push(<mesh key="he" geometry={head(fwd, ext, 0.36, 0.0124)} material={mat(GOLD, 0.95 * k)} />);
      // arc between the continued approach direction and the exit direction (the turn)
      const th0 = Math.atan2(app[1], app[0]), th1 = Math.atan2(ext[1], ext[0]);
      let dth = th1 - th0;
      while (dth > Math.PI) dth -= 2 * Math.PI;
      while (dth < -Math.PI) dth += 2 * Math.PI;
      const arc: V2[] = Array.from({length: 25}, (_, i) => [am[0] + Math.cos(th0 + (dth * i * show) / 24) * R * 0.55, am[1] + Math.sin(th0 + (dth * i * show) / 24) * R * 0.55] as V2);
      els.push(<mesh key="arc" geometry={band(arc, 0.05, 0.0126, false)} material={mat(GOLD, 0.85 * k)} />);
      if (o.label !== false && show > 0.6) {
        const deg = Math.abs((dth * 180) / Math.PI);
        const mid = th0 + dth / 2;
        els.push(<Label key="t" c={[am[0] + Math.cos(mid) * R * 1.05, am[1] + Math.sin(mid) * R * 1.05]} text={`${deg.toFixed(0)}°`} yaw={o.labelYaw ?? 0} color="#FFE2A0" a={k * clamp((show - 0.6) / 0.3)} />);
      }
      break;
    }
  }
  return <group>{els}</group>;
};
