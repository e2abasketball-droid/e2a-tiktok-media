// E2A Defensive Masterclass motion graphics (2026-12-01, Part 1). Opt-in ov3 types, pure functions of (play, play time,
// age) like every overlay: freezes, slow motion and replays carry them. Every one reads the RENDERED body (rig.ts poseAt ->
// choreo / engine pose = the pose the V3.3 mesh is skinned to), so the graphics sit on the feet and hips that are drawn.
// Red = the mistake, gold = the correction. No numbers are invented: nothing here prints a distance or a score.
//
//   dmDistance  {a, b, tone?, tones?: [playT, 'red'|'gold'][]}   E2A Distance Analyzer: floor bar between the fronts of
//               two bodies (pelvis projections moved 0.2 m toward each other), end caps; the colour follows `tones`.
//   dmFootwork  {player, plants?, base?, com?, dir?, tone?}       E2A Footwork Analyzer: gold contact pulse when a shoe
//               plants (detected on the pose: sole on the floor and still), thin base-of-support line between planted
//               feet, centre-of-mass floor dot (gold inside the base, red outside = off balance), direction cue from the
//               pelvis velocity.
//   dmHip       {player, route?: [x, y], danger?: [x, y]}         E2A Hip Direction Guide: thin gold arc around the hips
//               along the hip line of the skeleton, short gold line toward the containment route, subtle red floor band
//               on the protected danger lane.
//   dmReach     {player, side}                                     Reaching error: restrained red glow along the arm.
//   dmLane      {receiver, blocker?, hand?}                        Passing-lane indicator: thin perspective-correct line
//               ball -> receiver's hands; when the blocker's hand is within 0.35 m of it the line stops at the hand,
//               which gets a gold ring (lane pressured). Open lane = white.
//   dmTrail     {player, window?, tone?}                           Velocity trail of the pelvis on the floor (momentum).
import React from 'react';
import * as THREE from 'three';
import type {V3} from '../tactical/geometry.ts';
import {FIBA} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {sample} from '../tactical/play.ts';
import {W3} from './Athlete';
import {poseAt} from './rig.ts';
import {AFIX} from './athleteFix.ts';
import type {PlayWithActions} from './rig.ts';

type Tone = 'red' | 'gold' | 'white';
export type DefenseOv =
  | {type: 'dmDistance'; a: string; b: string; tone?: Tone; tones?: [number, Tone][]}
  | {type: 'dmFootwork'; player: string; plants?: boolean; base?: boolean; com?: boolean; dir?: boolean; tone?: Tone}
  | {type: 'dmHip'; player: string; route?: [number, number]; danger?: [number, number]}
  | {type: 'dmReach'; player: string; side: 0 | 1}
  | {type: 'dmLane'; receiver: string; blocker?: string; hand?: 0 | 1}
  | {type: 'dmTrail'; player: string; window?: number; tone?: Tone};

const GOLD = '#D9B45A';
const RED = '#E5483A';
const WHITE = '#F4F1EA';
const COL: Record<Tone, string> = {red: RED, gold: GOLD, white: WHITE};
const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eio = (x: number) => {
  const u = clamp(x);
  return u * u * (3 - 2 * u);
};
const mix = (a: string, b: string, u: number) => new THREE.Color(a).lerp(new THREE.Color(b), clamp(u)).getStyle();
const basic = (color: string, opacity: number, depthTest = true) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, depthTest, toneMapped: false, side: THREE.DoubleSide});

const cache = new WeakMap<object, Map<string, ReturnType<typeof poseAt>>>();
const poseOf = (play: Play, id: string, t: number) => {
  let m = cache.get(play);
  if (!m) cache.set(play, (m = new Map()));
  const k = `${id}|${t.toFixed(4)}`;
  const hit = m.get(k);
  if (hit) return hit;
  const f = sample(play, t);
  const p = poseAt(play as PlayWithActions, id, t, {holder: f.ball.holder ?? undefined, pos: f.ball.pos as V3}, RIM);
  if (m.size > 4000) m.clear();
  m.set(k, p);
  return p;
};

/** floor ribbon through 2D points */
const ribbon = (pts: [number, number][], w: number, z: number, taper = false) => {
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i], q = pts[Math.min(pts.length - 1, i + 1)], o = pts[Math.max(0, i - 1)];
    const dx = q[0] - o[0], dy = q[1] - o[1];
    const L = Math.hypot(dx, dy) || 1;
    const ww = taper ? w * (0.15 + 0.85 * (i / Math.max(1, pts.length - 1))) : w;
    const nx = -dy / L, ny = dx / L;
    for (const s of [-1, 1]) pos.push(...W3([p[0] + nx * s * ww * 0.5, p[1] + ny * s * ww * 0.5, z]));
    if (i < pts.length - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
/** 3D tube through points */
const tube = (pts: V3[], r: number) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...W3(p)))), Math.max(8, pts.length * 3), r, 6, false);

const Ring: React.FC<{at: [number, number]; r: number; w: number; col: string; op: number; z?: number}> = ({at, r, w, col, op, z = 0.014}) => (
  <mesh position={W3([at[0], at[1], z])} rotation={[-Math.PI / 2, 0, 0]} material={basic(col, op)} renderOrder={6}>
    <ringGeometry args={[Math.max(0.001, r - w / 2), r + w / 2, 48]} />
  </mesh>
);

/** foot = middle of the shoe on the floor; planted = sole low and the foot still */
const footOf = (p: ReturnType<typeof poseAt>, i: 0 | 1): V3 => [(p.ankle[i][0] + p.toe[i][0]) / 2, (p.ankle[i][1] + p.toe[i][1]) / 2, Math.min(p.ankle[i][2], p.toe[i][2])];
const plantedAt = (play: Play, id: string, i: 0 | 1, t: number) => {
  const a = footOf(poseOf(play, id, t), i), b = footOf(poseOf(play, id, Math.max(0, t - 1 / 30)), i);
  return a[2] < 0.075 && Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.012;
};
/** seconds since foot i last planted (Infinity if it has been down longer than `look` or is in the air) */
const sincePlant = (play: Play, id: string, i: 0 | 1, t: number, look = 0.6) => {
  if (!plantedAt(play, id, i, t)) return -1;
  for (let k = 1; k * (1 / 30) <= look; k++) if (!plantedAt(play, id, i, t - k / 30)) return (k - 1) / 30;
  return Infinity;
};

const Distance: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmDistance'}>; a: number}> = ({play, pt, o, a}) => {
  const pa = poseOf(play, o.a, pt).pelvis, pb = poseOf(play, o.b, pt).pelvis;
  const dx = pb[0] - pa[0], dy = pb[1] - pa[1];
  const L = Math.hypot(dx, dy) || 1;
  const ux = dx / L, uy = dy / L;
  const off = Math.min(0.2, L * 0.3);
  const A: [number, number] = [pa[0] + ux * off, pa[1] + uy * off], B: [number, number] = [pb[0] - ux * off, pb[1] - uy * off];
  let col = COL[o.tone ?? 'gold'];
  if (o.tones?.length) {
    let i = 0;
    while (i < o.tones.length - 1 && pt >= o.tones[i + 1][0]) i++;
    const prev = i > 0 ? COL[o.tones[i - 1][1]] : COL[o.tones[i][1]];
    col = mix(prev, COL[o.tones[i][1]], eio((pt - o.tones[i][0]) / 0.2));
  }
  const cap = (p: [number, number]): [number, number][] => [[p[0] - uy * 0.16, p[1] + ux * 0.16], [p[0] + uy * 0.16, p[1] - ux * 0.16]];
  return (
    <group>
      <mesh geometry={ribbon([A, B], 0.04, 0.013)} material={basic(col, 0.92 * a)} renderOrder={6} />
      <mesh geometry={ribbon([A, B], 0.16, 0.012)} material={basic(col, 0.12 * a)} renderOrder={5} />
      <mesh geometry={ribbon(cap(A), 0.035, 0.014)} material={basic(col, 0.95 * a)} renderOrder={6} />
      <mesh geometry={ribbon(cap(B), 0.035, 0.014)} material={basic(col, 0.95 * a)} renderOrder={6} />
    </group>
  );
};

const Footwork: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmFootwork'}>; a: number}> = ({play, pt, o, a}) => {
  const p = poseOf(play, o.player, pt);
  const col = COL[o.tone ?? 'gold'];
  const feet = ([0, 1] as const).map((i) => ({f: footOf(p, i), age: sincePlant(play, o.player, i, pt)}));
  const planted = feet.filter((x) => x.age >= 0);
  const out: React.ReactNode[] = [];
  if (o.plants !== false)
    feet.forEach((x, i) => {
      if (x.age < 0) return;
      const at: [number, number] = [x.f[0], x.f[1]];
      out.push(<Ring key={`s${i}`} at={at} r={0.14} w={0.016} col={col} op={0.75 * a} />);
      if (Number.isFinite(x.age) && x.age < 0.5) {
        const u = x.age / 0.5;
        out.push(<Ring key={`p${i}`} at={at} r={0.12 + 0.16 * u} w={0.03 * (1 - u) + 0.006} col={col} op={0.85 * a * (1 - u)} />);
      }
    });
  if (o.base !== false && planted.length === 2) out.push(<mesh key="base" geometry={ribbon([[planted[0].f[0], planted[0].f[1]], [planted[1].f[0], planted[1].f[1]]], 0.014, 0.012)} material={basic(col, 0.45 * a)} renderOrder={5} />);
  if (o.com !== false) {
    // centre of mass ~ pelvis projected on the floor; balanced if it sits over the segment between the feet (+-0.14 m)
    const c: [number, number] = [p.pelvis[0], p.pelvis[1]];
    const A = feet[0].f, B = feet[1].f;
    const ex = B[0] - A[0], ey = B[1] - A[1];
    const L2 = ex * ex + ey * ey || 1;
    const u = ((c[0] - A[0]) * ex + (c[1] - A[1]) * ey) / L2;
    const qx = A[0] + clamp(u, 0, 1) * ex, qy = A[1] + clamp(u, 0, 1) * ey;
    const off = Math.hypot(c[0] - qx, c[1] - qy);
    const bal = planted.length >= 1 && off < 0.16 && u > -0.12 && u < 1.12;
    const cc = bal ? col : RED;
    out.push(
      <group key="com">
        <mesh position={W3([c[0], c[1], 0.016])} rotation={[-Math.PI / 2, 0, 0]} material={basic(cc, 0.95 * a)} renderOrder={7}>
          <circleGeometry args={[0.045, 24]} />
        </mesh>
        <mesh geometry={tube([[c[0], c[1], 0.02], [c[0], c[1], p.pelvis[2] - 0.12]], 0.005)} material={basic(cc, 0.35 * a)} renderOrder={7} />
      </group>,
    );
  }
  if (o.dir) {
    const q = poseOf(play, o.player, Math.max(0, pt - 0.12)).pelvis;
    const vx = (p.pelvis[0] - q[0]) / 0.12, vy = (p.pelvis[1] - q[1]) / 0.12;
    const sp = Math.hypot(vx, vy);
    if (sp > 0.45) {
      const L = Math.min(0.75, 0.25 + sp * 0.18);
      const ux = vx / sp, uy = vy / sp;
      const s: [number, number] = [p.pelvis[0] + ux * 0.25, p.pelvis[1] + uy * 0.25];
      const e: [number, number] = [s[0] + ux * L, s[1] + uy * L];
      const w = clamp((sp - 0.45) / 0.5);
      out.push(
        <group key="dir">
          <mesh geometry={ribbon([s, e], 0.05, 0.015, true)} material={basic(col, 0.85 * a * w)} renderOrder={6} />
          <mesh geometry={ribbon([[e[0] - uy * 0.09 - ux * 0.12, e[1] + ux * 0.09 - uy * 0.12], e, [e[0] + uy * 0.09 - ux * 0.12, e[1] - ux * 0.09 - uy * 0.12]], 0.03, 0.015)} material={basic(col, 0.85 * a * w)} renderOrder={6} />
        </group>,
      );
    }
  }
  return <group>{out}</group>;
};

const Hip: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmHip'}>; a: number}> = ({play, pt, o, a}) => {
  const p = poseOf(play, o.player, pt);
  const rx = p.hip[1][0] - p.hip[0][0], ry = p.hip[1][1] - p.hip[0][1];
  const rl = Math.hypot(rx, ry) || 1;
  const F: [number, number] = [-ry / rl, rx / rl];
  const h = Math.atan2(F[1], F[0]);
  const z = (p.hip[0][2] + p.hip[1][2]) / 2;
  const c = p.pelvis;
  const arc: V3[] = [];
  // V2 (AFIX.overlay): the arc runs OUTSIDE the mesh hips (r 0.42 m; the V3.2 body is ~0.36 m wide at the shorts)
  // and is depth-tested, so the body hides the far side instead of the arc slicing through the torso
  const R = AFIX.overlay ? 0.42 : 0.34;
  const dt = !AFIX.overlay;
  for (let k = 0; k <= 24; k++) {
    const ang = h - 1.25 + (2.5 * k) / 24;
    arc.push([c[0] + Math.cos(ang) * R, c[1] + Math.sin(ang) * R, z]);
  }
  const out: React.ReactNode[] = [
    <mesh key="arc" geometry={tube(arc, AFIX.overlay ? 0.01 : 0.008)} material={basic(GOLD, 0.95 * a, !dt)} renderOrder={19} />,
    <mesh key="tick" geometry={tube([[c[0] + F[0] * (R - 0.04), c[1] + F[1] * (R - 0.04), z], [c[0] + F[0] * (R + 0.12), c[1] + F[1] * (R + 0.12), z]], 0.01)} material={basic(GOLD, 0.95 * a, !dt)} renderOrder={19} />,
  ];
  if (o.route) {
    const dx = o.route[0] - c[0], dy = o.route[1] - c[1];
    const L = Math.hypot(dx, dy) || 1;
    const ux = dx / L, uy = dy / L;
    const s: [number, number] = [c[0] + ux * 0.35, c[1] + uy * 0.35];
    const e: [number, number] = [c[0] + ux * 1.35, c[1] + uy * 1.35];
    out.push(<mesh key="route" geometry={ribbon([s, e], 0.045, 0.015, true)} material={basic(GOLD, 0.9 * a)} renderOrder={6} />);
    out.push(<mesh key="rhead" geometry={ribbon([[e[0] - uy * 0.1 - ux * 0.14, e[1] + ux * 0.1 - uy * 0.14], e, [e[0] + uy * 0.1 - ux * 0.14, e[1] - ux * 0.1 - uy * 0.14]], 0.03, 0.015)} material={basic(GOLD, 0.9 * a)} renderOrder={6} />);
  }
  if (o.danger) {
    const dx = o.danger[0] - c[0], dy = o.danger[1] - c[1];
    const L = Math.hypot(dx, dy) || 1;
    const ux = dx / L, uy = dy / L;
    const s: [number, number] = [c[0] + ux * 0.45, c[1] + uy * 0.45];
    const e: [number, number] = [c[0] + ux * 1.5, c[1] + uy * 1.5];
    out.push(<mesh key="danger" geometry={ribbon([s, e], 0.3, 0.011)} material={basic(RED, 0.22 * a)} renderOrder={5} />);
    out.push(<mesh key="dline" geometry={ribbon([s, e], 0.02, 0.013)} material={basic(RED, 0.75 * a)} renderOrder={6} />);
    const m: [number, number] = [(s[0] + e[0]) / 2, (s[1] + e[1]) / 2];
    const k = 0.09;
    out.push(<mesh key="x1" geometry={ribbon([[m[0] - k, m[1] - k], [m[0] + k, m[1] + k]], 0.03, 0.015)} material={basic(RED, 0.9 * a)} renderOrder={6} />);
    out.push(<mesh key="x2" geometry={ribbon([[m[0] - k, m[1] + k], [m[0] + k, m[1] - k]], 0.03, 0.015)} material={basic(RED, 0.9 * a)} renderOrder={6} />);
  }
  return <group>{out}</group>;
};

const Reach: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmReach'}>; a: number}> = ({play, pt, o, a}) => {
  const p = poseOf(play, o.player, pt);
  const i = o.side;
  const pts: V3[] = [p.shoulder[i], p.elbow[i], p.wrist[i], p.hand[i]];
  return (
    <group>
      <mesh geometry={tube(pts, 0.05)} material={basic(RED, 0.22 * a, false)} renderOrder={18} />
      <mesh geometry={tube(pts, 0.016)} material={basic(RED, 0.9 * a, false)} renderOrder={19} />
      <mesh position={W3(p.hand[i])} material={basic(RED, 0.9 * a, false)} renderOrder={19}>
        <sphereGeometry args={[0.03, 14, 10]} />
      </mesh>
    </group>
  );
};

const Lane: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmLane'}>; a: number}> = ({play, pt, o, a}) => {
  const f = sample(play, pt);
  const ball = f.ball.pos as V3;
  const r = poseOf(play, o.receiver, pt);
  const tgt: V3 = [(r.hand[0][0] + r.hand[1][0]) / 2, (r.hand[0][1] + r.hand[1][1]) / 2, (r.hand[0][2] + r.hand[1][2]) / 2];
  let end = tgt;
  let blocked: V3 | null = null;
  if (o.blocker) {
    const h = poseOf(play, o.blocker, pt).hand[o.hand ?? 0];
    const d = [tgt[0] - ball[0], tgt[1] - ball[1], tgt[2] - ball[2]];
    const L2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1;
    const u = clamp(((h[0] - ball[0]) * d[0] + (h[1] - ball[1]) * d[1] + (h[2] - ball[2]) * d[2]) / L2);
    const q: V3 = [ball[0] + d[0] * u, ball[1] + d[1] * u, ball[2] + d[2] * u];
    if (Math.hypot(h[0] - q[0], h[1] - q[1], h[2] - q[2]) < 0.35 && u > 0.02 && u < 0.98) {
      end = q;
      blocked = h;
    }
  }
  const col = blocked ? GOLD : WHITE;
  // dashed: segments of 0.22 m with 0.12 m gaps
  const dx = end[0] - ball[0], dy = end[1] - ball[1], dz = end[2] - ball[2];
  const L = Math.hypot(dx, dy, dz);
  const segs: React.ReactNode[] = [];
  for (let s = 0.15, k = 0; s < L; s += 0.34, k++) {
    const e = Math.min(L, s + 0.22);
    const P = (u: number): V3 => [ball[0] + (dx * u) / L, ball[1] + (dy * u) / L, ball[2] + (dz * u) / L];
    segs.push(<mesh key={k} geometry={tube([P(s), P(e)], 0.011)} material={basic(col, 0.9 * a, false)} renderOrder={17} />);
  }
  return (
    <group>
      {segs}
      {blocked && (
        <mesh position={W3(blocked)} material={basic(GOLD, 0.95 * a, false)} renderOrder={19}>
          <torusGeometry args={[0.1, 0.012, 8, 40]} />
        </mesh>
      )}
    </group>
  );
};

const Trail: React.FC<{play: Play; pt: number; o: Extract<DefenseOv, {type: 'dmTrail'}>; a: number}> = ({play, pt, o, a}) => {
  const w = o.window ?? 0.6;
  const pts: [number, number][] = [];
  for (let k = 0; k <= 18; k++) {
    const t = Math.max(0, pt - w + (w * k) / 18);
    const p = poseOf(play, o.player, t).pelvis;
    pts.push([p[0], p[1]]);
  }
  return <mesh geometry={ribbon(pts, 0.11, 0.012, true)} material={basic(COL[o.tone ?? 'red'], 0.55 * a)} renderOrder={5} />;
};

export const Defense3D: React.FC<{play: Play; pt: number; o: DefenseOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = clamp(pt, 0, play.duration);
  switch (o.type) {
    case 'dmDistance':
      return <Distance play={play} pt={t} o={o} a={a} />;
    case 'dmFootwork':
      return <Footwork play={play} pt={t} o={o} a={a} />;
    case 'dmHip':
      return <Hip play={play} pt={t} o={o} a={a} />;
    case 'dmReach':
      return <Reach play={play} pt={t} o={o} a={a} />;
    case 'dmLane':
      return <Lane play={play} pt={t} o={o} a={a} />;
    case 'dmTrail':
      return <Trail play={play} pt={t} o={o} a={a} />;
    default:
      return null;
  }
};
