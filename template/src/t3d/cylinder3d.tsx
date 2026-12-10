// E2A_CylinderVisualizer + E2A_ContactAnalysis (2026-12-01, "The Cylinder Principle", E2A Basketball Rules Explained).
// Opt-in ov3 types, pure functions of (play, play time, age) like every other overlay, so freezes, slow motion and
// replays carry them. They read the RENDERED body (rig.ts poseAt -> choreo / engine pose, the pose the V3.3 mesh is
// skinned to), so the cylinder stands on the feet that are drawn and turns with the hips that are drawn.
//
//   cylinder {player, role?, states?, state?, fixed?, height?, reveal?, top?, lines?, label?}
//     FIBA 2026 art. 33.1: the cylinder is NOT one universal tube. The footprint is an egg in the player's own frame
//     whose radii scale with the player's height and depend on the role:
//       defender / offBall  front = palms of the hands (stance) · rear = buttocks · sides = outer edge of arms and legs
//       withBall            front = feet, bent knees and arms holding the ball above the hips · rear = buttocks ·
//                           sides = outer edge of elbows and legs
//     States (art. 33 teaching): HIDDEN · REVEALING (floor contour draws, vertical lines rise, then the side and the
//     top marker) · NEUTRAL (white) · LEGAL_VERTICALITY (gold) · CONTACT_ANALYSIS (white, brighter) · ILLEGAL_CONTACT
//     (restrained red) · FADING_OUT. `states` = [[playT, STATE], ...] keyed on PLAY time (so a replay re-lives them);
//     colours cross-fade over 0.25 s. The top ring is a visual aid at `height` (default 1.25 x player height), drawn
//     dashed and fading upward: it is NOT a legal ceiling (art. 33.3: the position extends to the ceiling).
//     `fixed` = {at: [x, y], heading}: a cylinder frozen where a player WAS (e.g. the attacker's take-off spot).
//   contact {at: [x, y, z], tone?: 'gold' | 'red' | 'white', r?}
//     the decisive contact point measured on the real 3D poses (scripts/qc-cylinder.mts): a small ring facing the
//     camera plane + one soft pulse. Never drawn where the bodies do not touch.
import React from 'react';
import * as THREE from 'three';
import type {V3} from '../tactical/geometry.ts';
import {FIBA} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {sample} from '../tactical/play.ts';
import {W3} from './Athlete';
import {poseAt, PLAYER_HEIGHTS} from './rig.ts';
import type {PlayWithActions} from './rig.ts';

export type CylState = 'HIDDEN' | 'REVEALING' | 'NEUTRAL' | 'LEGAL_VERTICALITY' | 'CONTACT_ANALYSIS' | 'ILLEGAL_CONTACT' | 'FADING_OUT';
export type CylRole = 'defender' | 'offBall' | 'withBall';
export type CylinderOv =
  | {type: 'cylinder'; player: string; role?: CylRole; state?: CylState; states?: [number, CylState][]; /** keys on the overlay's own age (s since `from`) instead of play time: for freezes */ statesAge?: [number, CylState][]; fixed?: {at: [number, number]; heading: number};
      height?: number; reveal?: number; top?: boolean; lines?: number; scale?: number;
      /** V2 (2026-12-01 18:03Z brief, E2A_CylinderVisualizer_V2): 'v2' = thin floor contour, 4 key vertical contours
       *  (front / back / sides) fading upward, a whisper of surface and a soft top ring: no cage of equal bars */
      style?: 'v1' | 'v2';
      /** V2: targeted red indicator instead of a red tube: a red arc on the FRONT of the contour (floor and at `z`) where
       *  the offending arm leaves the cylinder, from play time `at`. The cylinder itself stays neutral. */
      breach?: {at: number; z: number; span?: number}}
  | {type: 'contact'; at: V3; tone?: 'gold' | 'red' | 'white'; r?: number}
  /** E2A_ContactScanner: the path of one joint (hand / wrist / elbow) between play times t0 and the current time (or
   *  `t1`), drawn as a tapered ribbon facing up, over the bodies. `refPlay` (via `fromPlay` in the shot) = the same
   *  joint in ANOTHER play at the same play time (E2A_GhostReplay: the legal reference path). */
  | {type: 'limbTrail'; player: string; joint: 'hand' | 'wrist' | 'elbow'; side: 0 | 1; t0: number; t1?: number; color?: string; width?: number; refPlay?: Play; fromPlay?: string; onTop?: boolean}
  /** E2A_GhostReplay: a faint capsule silhouette of `player` as posed in `refPlay` (the legal branch) at the current
   *  play time (or `t`): the legal vertical reference over the actual illegal action */
  | {type: 'ghostBody'; player: string; refPlay?: Play; fromPlay?: string; t?: number; color?: string; opacity?: number};

const GOLD = '#D9B45A';
const WHITE = '#F4F1EA';
const RED = '#E5483A';
const COL: Record<CylState, string> = {HIDDEN: WHITE, REVEALING: WHITE, NEUTRAL: WHITE, LEGAL_VERTICALITY: GOLD, CONTACT_ANALYSIS: WHITE, ILLEGAL_CONTACT: RED, FADING_OUT: WHITE};
const VIS: Record<CylState, number> = {HIDDEN: 0, REVEALING: 1, NEUTRAL: 1, LEGAL_VERTICALITY: 1, CONTACT_ANALYSIS: 1.15, ILLEGAL_CONTACT: 1.1, FADING_OUT: 0};
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const eio = (x: number) => {
  const u = clamp(x);
  return u * u * (3 - 2 * u);
};
const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];

/** footprint radii (m) for a player of height H in a role (art. 33.1); front is along the hips' heading */
export const cylRadii = (H: number, role: CylRole = 'defender') => {
  const k = H / 1.95;
  return role === 'withBall' ? {front: 0.42 * k, rear: 0.2 * k, side: 0.38 * k} : {front: 0.45 * k, rear: 0.2 * k, side: 0.42 * k};
};
/** egg outline in the player's frame (f = forward, s = to the right), n points, closed */
const eggPts = (r: {front: number; rear: number; side: number}, n = 72): [number, number][] => {
  const out: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a), s = Math.sin(a);
    out.push([c * (c >= 0 ? r.front : r.rear), s * r.side]);
  }
  return out;
};

const mix = (a: string, b: string, u: number) => new THREE.Color(a).lerp(new THREE.Color(b), clamp(u)).getStyle();
/** colour + visibility at play time t from the keyed states (cross-fade 0.25 s) */
const stateAt = (o: Extract<CylinderOv, {type: 'cylinder'}>, tPlay: number, age: number): {col: string; vis: number; reveal: number; s: CylState} => {
  const ks = o.statesAge ?? o.states ?? [[-1e9, o.state ?? 'NEUTRAL']];
  const t = o.statesAge ? age : tPlay;
  let i = 0;
  while (i < ks.length - 1 && t >= ks[i + 1][0]) i++;
  const [t0, s] = ks[i];
  const prev = i > 0 ? ks[i - 1][1] : s;
  const u = eio((t - t0) / 0.25);
  const col = mix(COL[prev], COL[s], u);
  const vis = VIS[prev] + (VIS[s] - VIS[prev]) * u;
  // REVEALING: 0..1 over `reveal` s from its key; every later state is fully built
  const rv = o.reveal ?? 1.2;
  const firstReveal = ks.find((k) => k[1] === 'REVEALING');
  const reveal = firstReveal ? clamp((t - firstReveal[0]) / rv) : 1;
  return {col, vis, reveal, s};
};

const basic = (color: string, opacity: number, depthTest = true) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, depthTest, toneMapped: false, side: THREE.DoubleSide});

/** floor ribbon along a polyline (world floor points) */
const ribbon = (pts: [number, number][], w: number, z: number) => {
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i], q = pts[Math.min(pts.length - 1, i + 1)], o = pts[Math.max(0, i - 1)];
    const dx = q[0] - o[0], dy = q[1] - o[1];
    const L = Math.hypot(dx, dy) || 1;
    const nx = -dy / L, ny = dx / L;
    for (const s of [-1, 1]) pos.push(...W3([p[0] + nx * s * w * 0.5, p[1] + ny * s * w * 0.5, z]));
    if (i < pts.length - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
/** the translucent side: a vertical band along the outline, alpha fading upward via vertex colours (premultiplied
 *  toward black, additive blending: no sorting artefacts, never darkens the players) */
const sideGeo = (pts: [number, number][], h0: number, h1: number) => {
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  const rows = 6;
  for (let i = 0; i < pts.length; i++) {
    for (let r = 0; r <= rows; r++) {
      const v = r / rows;
      pos.push(...W3([pts[i][0], pts[i][1], h0 + (h1 - h0) * v]));
      const a = Math.pow(1 - v, 1.6) * 0.9 + 0.1 * (1 - v);
      col.push(a, a, a);
    }
    if (i < pts.length - 1)
      for (let r = 0; r < rows; r++) {
        const a = i * (rows + 1) + r, b = (i + 1) * (rows + 1) + r;
        idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
};
/** a thin vertical line from z0 to z1 that fades toward its top (vertex colours, additive) */
const lineGeo = (x: number, y: number, nx: number, ny: number, w: number, z0: number, z1: number) => {
  const pos: number[] = [];
  const col: number[] = [];
  const rows = 5;
  const idx: number[] = [];
  for (let r = 0; r <= rows; r++) {
    const v = r / rows;
    const z = z0 + (z1 - z0) * v;
    pos.push(...W3([x - nx * w, y - ny * w, z]), ...W3([x + nx * w, y + ny * w, z]));
    const a = 1 - 0.85 * v;
    col.push(a, a, a, a, a, a);
    if (r < rows) idx.push(2 * r, 2 * r + 1, 2 * r + 2, 2 * r + 1, 2 * r + 3, 2 * r + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
};
const addMat = (color: string, opacity: number) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, vertexColors: true, blending: THREE.AdditiveBlending});

const poseOf = (play: Play, id: string, t: number) => {
  const f = sample(play, t);
  return poseAt(play as PlayWithActions, id, t, {holder: f.ball.holder ?? undefined, pos: f.ball.pos as V3}, RIM);
};

export const Cylinder3D: React.FC<{play: Play; pt: number; o: CylinderOv & {age: number}; a: number}> = ({play, pt, o, a}) => {
  const t = clamp(pt, 0, play.duration);
  if (o.type === 'limbTrail') return <LimbTrail play={play} pt={t} o={o} a={a} />;
  if (o.type === 'ghostBody') return <GhostBody play={play} pt={t} o={o} a={a} />;
  if (o.type === 'contact') {
    const col = o.tone === 'red' ? RED : o.tone === 'white' ? WHITE : GOLD;
    const r = o.r ?? 0.13;
    const pulse = 1 + 0.6 * Math.max(0, 1 - o.age / 0.45);
    const pa = Math.max(0, 1 - o.age / 0.45);
    return (
      <group position={W3(o.at)}>
        {/* ring + dot always on top: a contact marker must never hide behind the body it is on */}
        <mesh renderOrder={20} material={basic(col, 0.95 * a, false)}>
          <torusGeometry args={[r, 0.011, 8, 48]} />
        </mesh>
        <mesh renderOrder={20} material={basic(col, 0.9 * a, false)}>
          <sphereGeometry args={[0.028, 16, 12]} />
        </mesh>
        <mesh renderOrder={19} scale={pulse} material={basic(col, 0.45 * a * pa, false)}>
          <torusGeometry args={[r, 0.02, 8, 48]} />
        </mesh>
      </group>
    );
  }
  const st = stateAt(o, t, o.age);
  const alpha = a * clamp(st.vis, 0, 1.2);
  if (alpha <= 0.002) return null;
  const H = PLAYER_HEIGHTS[o.player] ?? 2.0;
  const R0 = cylRadii(H, o.role);
  const sc = o.scale ?? 1;
  const R = {front: R0.front * sc, rear: R0.rear * sc, side: R0.side * sc};
  let cx: number, cy: number, hd: number;
  if (o.fixed) {
    [cx, cy] = o.fixed.at;
    hd = o.fixed.heading;
  } else {
    const p = poseOf(play, o.player, t);
    cx = (p.ankle[0][0] + p.ankle[1][0]) / 2;
    cy = (p.ankle[0][1] + p.ankle[1][1]) / 2;
    hd = p.heading;
  }
  const F: [number, number] = [Math.cos(hd), Math.sin(hd)];
  const Rt: [number, number] = [Math.sin(hd), -Math.cos(hd)];
  const local = eggPts(R);
  const world = local.map(([f, s]) => [cx + F[0] * f + Rt[0] * s, cy + F[1] * f + Rt[1] * s] as [number, number]);
  const top = o.height ?? H * 1.25;
  const rv = st.reveal;
  // reveal choreography: contour draws (0-0.45), lines rise (0.25-0.8), side + top marker fade in (0.6-1)
  const uRing = eo(rv / 0.45);
  const uLines = eio((rv - 0.25) / 0.55);
  const uSide = eio((rv - 0.6) / 0.4);
  const nRing = Math.max(2, Math.round(world.length * uRing));
  if (o.style === 'v2') return <CylV2 world={world} local={local} cx={cx} cy={cy} top={top} st={st} alpha={alpha} uRing={uRing} uLines={uLines} uSide={uSide} nRing={nRing} breach={o.breach} t={t} />;
  const nLines = o.lines ?? 12;
  const lines: React.ReactNode[] = [];
  for (let i = 0; i < nLines && uLines > 0; i++) {
    const j = Math.round((i / nLines) * (local.length - 1));
    const [x, y] = world[j];
    // line faces the cylinder's outward normal, rotated 90 deg (thin side toward the axis)
    const nx = -(y - cy), ny = x - cx;
    const L = Math.hypot(nx, ny) || 1;
    lines.push(<mesh key={i} geometry={lineGeo(x, y, nx / L, ny / L, 0.0065, 0.02, 0.02 + (top - 0.02) * uLines)} material={addMat(st.col, 0.75 * alpha)} renderOrder={6} />);
  }
  // dashed top marker: 24 dashes, fading in last; it is a visual aid, not a ceiling
  const dashes: React.ReactNode[] = [];
  if (o.top !== false && uSide > 0)
    for (let d = 0; d < 24; d++) {
      const i0 = Math.round((d / 24) * (world.length - 1));
      const i1 = Math.round(((d + 0.55) / 24) * (world.length - 1));
      const seg = world.slice(i0, i1 + 1);
      if (seg.length < 2) continue;
      dashes.push(<mesh key={d} geometry={ribbonVert(seg, top)} material={basic(st.col, 0.55 * alpha * uSide)} renderOrder={6} />);
    }
  return (
    <group>
      {/* floor: soft fill + crisp contour */}
      <mesh geometry={floorFill(world, cx, cy)} material={basic(st.col, 0.1 * alpha * uRing)} renderOrder={3} />
      <mesh geometry={ribbon(world.slice(0, nRing), 0.04, 0.013)} material={basic(st.col, 0.95 * alpha)} renderOrder={4} />
      {lines}
      {uSide > 0 && <mesh geometry={sideGeo(world, 0.02, top)} material={addMat(st.col, 0.16 * alpha * uSide)} renderOrder={5} />}
      {dashes}
    </group>
  );
};
/** a short horizontal band at height z along floor points (the dashed top marker) */
const ribbonVert = (pts: [number, number][], z: number) => {
  const pos: number[] = [];
  const idx: number[] = [];
  const w = 0.012;
  for (let i = 0; i < pts.length; i++) {
    pos.push(...W3([pts[i][0], pts[i][1], z - w]), ...W3([pts[i][0], pts[i][1], z + w]));
    if (i < pts.length - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
const floorFill = (pts: [number, number][], cx: number, cy: number) => {
  const pos: number[] = [...W3([cx, cy, 0.011])];
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) {
    pos.push(...W3([pts[i][0], pts[i][1], 0.011]));
    if (i < pts.length - 1) idx.push(0, i + 1, i + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};

// ---------------- V2 (2026-12-01 18:03Z) ----------------
type StInfo = {col: string; vis: number; reveal: number; s: CylState};
/** E2A_CylinderVisualizer_V2: thin contour, 4 key contours, a whisper of surface, soft top ring; illegal = targeted arc */
const CylV2: React.FC<{world: [number, number][]; local: [number, number][]; cx: number; cy: number; top: number; st: StInfo; alpha: number; uRing: number; uLines: number; uSide: number; nRing: number;
  breach?: {at: number; z: number; span?: number}; t: number}> = ({world, cx, cy, top, st, alpha, uRing, uLines, uSide, nRing, breach, t}) => {
  // in V2 the cylinder never turns into a red tube: the illegal state keeps it neutral and the breach arc carries the red
  const col = st.s === 'ILLEGAL_CONTACT' ? WHITE : st.col;
  const n = world.length - 1;
  const keyIdx = [0, Math.round(n / 4), Math.round(n / 2), Math.round((3 * n) / 4)];   // front, side, back, side
  const lines = uLines > 0 ? keyIdx.map((j, i) => {
    const [x, y] = world[j];
    const nx = -(y - cy), ny = x - cx;
    const L = Math.hypot(nx, ny) || 1;
    return <mesh key={i} geometry={lineGeo(x, y, nx / L, ny / L, 0.0045, 0.02, 0.02 + (top - 0.02) * uLines)} material={addMat(col, 0.7 * alpha)} renderOrder={6} />;
  }) : null;
  const bOn = breach ? eio((t - breach.at) / 0.2) : 0;
  const span = breach?.span ?? 0.12;   // fraction of the outline on each side of the front
  const arcIdx = (k: number) => {
    const m = Math.round(span * n);
    const out: [number, number][] = [];
    for (let i = -m; i <= m; i++) out.push(world[(i + n) % n]);
    return out;
  };
  return (
    <group>
      <mesh geometry={floorFill(world, cx, cy)} material={basic(col, 0.05 * alpha * uRing)} renderOrder={3} />
      <mesh geometry={ribbon(world.slice(0, nRing), 0.018, 0.013)} material={basic(col, 0.9 * alpha)} renderOrder={4} />
      {lines}
      {uSide > 0 && <mesh geometry={sideGeo(world, 0.02, top)} material={addMat(col, 0.07 * alpha * uSide)} renderOrder={5} />}
      {uSide > 0 && <mesh geometry={ribbonVert(world, top)} material={basic(col, 0.28 * alpha * uSide)} renderOrder={6} />}
      {bOn > 0 && breach && (
        <group>
          <mesh geometry={ribbon(arcIdx(0), 0.045, 0.016)} material={basic(RED, 0.95 * alpha * bOn)} renderOrder={7} />
          <mesh geometry={ribbonVert(arcIdx(0), breach.z)} material={basic(RED, 0.9 * alpha * bOn, false)} renderOrder={21} />
          <mesh geometry={lineGeo(world[0][0], world[0][1], -(world[0][1] - cy), world[0][0] - cx, 0.006, 0.02, breach.z)} material={addMat(RED, 0.8 * alpha * bOn)} renderOrder={7} />
        </group>
      )}
    </group>
  );
};

const JOINT = (p: ReturnType<typeof poseOf>, j: 'hand' | 'wrist' | 'elbow', side: 0 | 1): V3 => (j === 'hand' ? p.hand[side] : j === 'wrist' ? p.wrist[side] : p.elbow[side]);

/** tapered ribbon through 3D points, facing the camera roughly (widened along the up axis and the path normal) */
const trailGeo = (pts: V3[], w: number) => {
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i], q = pts[Math.min(pts.length - 1, i + 1)], o = pts[Math.max(0, i - 1)];
    const d = [q[0] - o[0], q[1] - o[1], q[2] - o[2]];
    const L = Math.hypot(d[0], d[1], d[2]) || 1;
    // offset perpendicular to the path in the vertical plane through it
    let nx = -d[0] * d[2] / L / L, ny = -d[1] * d[2] / L / L, nz = 1 - (d[2] * d[2]) / (L * L);
    const nl = Math.hypot(nx, ny, nz) || 1;
    nx /= nl; ny /= nl; nz /= nl;
    const u = pts.length > 1 ? i / (pts.length - 1) : 1;
    const ww = w * (0.25 + 0.75 * u);
    pos.push(...W3([p[0] - nx * ww, p[1] - ny * ww, p[2] - nz * ww]), ...W3([p[0] + nx * ww, p[1] + ny * ww, p[2] + nz * ww]));
    const a = 0.15 + 0.85 * u;
    col.push(a, a, a, a, a, a);
    if (i < pts.length - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
};

const LimbTrail: React.FC<{play: Play; pt: number; o: Extract<CylinderOv, {type: 'limbTrail'}>; a: number}> = ({play, pt, o, a}) => {
  const src = o.refPlay ?? play;
  const t1 = Math.min(o.t1 ?? pt, pt, src.duration);
  if (t1 <= o.t0 + 1e-3) return null;
  const N = Math.max(2, Math.round((t1 - o.t0) * 90));
  const pts: V3[] = [];
  for (let k = 0; k <= N; k++) pts.push(JOINT(poseOf(src, o.player, o.t0 + ((t1 - o.t0) * k) / N), o.joint, o.side));
  const col = o.color ?? RED;
  const head = pts[pts.length - 1];
  return (
    <group>
      <mesh geometry={trailGeo(pts, o.width ?? 0.022)} material={new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: 0.9 * a, depthWrite: false, depthTest: !o.onTop, toneMapped: false, side: THREE.DoubleSide, vertexColors: true})} renderOrder={o.onTop ? 18 : 8} />
      <mesh position={W3(head)} renderOrder={o.onTop ? 18 : 8} material={basic(col, 0.95 * a, !o.onTop)}>
        <sphereGeometry args={[0.022, 14, 10]} />
      </mesh>
    </group>
  );
};

/** capsule between two joints */
const Bone: React.FC<{a: V3; b: V3; r: number; mat: THREE.Material}> = ({a, b, r, mat}) => {
  const A = new THREE.Vector3(...W3(a)), B = new THREE.Vector3(...W3(b));
  const mid = A.clone().add(B).multiplyScalar(0.5);
  const d = B.clone().sub(A);
  const L = d.length();
  if (L < 1e-4) return null;
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return (
    <mesh position={mid} quaternion={q} material={mat} renderOrder={9}>
      <capsuleGeometry args={[r, L, 4, 10]} />
    </mesh>
  );
};

const GhostBody: React.FC<{play: Play; pt: number; o: Extract<CylinderOv, {type: 'ghostBody'}>; a: number}> = ({play, pt, o, a}) => {
  const src = o.refPlay ?? play;
  const p = poseOf(src, o.player, clamp(o.t ?? pt, 0, src.duration));
  const mat = new THREE.MeshBasicMaterial({color: o.color ?? GOLD, transparent: true, opacity: (o.opacity ?? 0.22) * a, depthWrite: false, toneMapped: false});
  const mid = (u: V3, v: V3): V3 => [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2, (u[2] + v[2]) / 2];
  const hips = mid(p.hip[0], p.hip[1]);
  return (
    <group>
      <Bone a={hips} b={p.chest} r={0.13} mat={mat} />
      <Bone a={p.chest} b={p.head} r={0.1} mat={mat} />
      {[0, 1].map((i) => (
        <group key={i}>
          <Bone a={p.hip[i]} b={p.knee[i]} r={0.075} mat={mat} />
          <Bone a={p.knee[i]} b={p.ankle[i]} r={0.06} mat={mat} />
          <Bone a={p.shoulder[i]} b={p.elbow[i]} r={0.05} mat={mat} />
          <Bone a={p.elbow[i]} b={p.wrist[i]} r={0.042} mat={mat} />
          <Bone a={p.wrist[i]} b={p.hand[i]} r={0.035} mat={mat} />
        </group>
      ))}
    </group>
  );
};
