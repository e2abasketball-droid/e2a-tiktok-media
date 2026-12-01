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
      height?: number; reveal?: number; top?: boolean; lines?: number; scale?: number}
  | {type: 'contact'; at: V3; tone?: 'gold' | 'red' | 'white'; r?: number};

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
