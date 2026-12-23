// E2A INNOVATION LAB (2026-12-20) - Project 03 VISUAL INTELLIGENCE 2.0: world-space 3D layer.
//
// <VI3D play pt layers yaw /> goes INSIDE a Scene3D (exactly like <Overlays3D/>): every element is anchored on the court
// floor at the REAL live positions of the players at play time `pt`, and WHAT is shown comes from analytics.ts:
//   - states (lane status, role, advantage, window...) come from the memoised play TIMELINE after hysteresis
//     (stableCat: a new state must persist 0.2 s, switching off 0.3 s), so nothing flickers frame to frame;
//   - every entity has a STABLE React key (`lane:O2>O3`, `role:X4`, ...) and fades in/out from the time since its stable
//     state began / ended (stateAt), never from a per-frame raw value;
//   - POTENTIAL = thin dashed, REAL (the actual pass from play.ball) = solid;
//   - red only for defensive errors (guess, late closeout, ball outside the body-orientation cone, late defender).
// Pure function of (play, pt): seeking, freezes and rewinds give the same picture. No engine file is modified.
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../../tactical/play.ts';
import {W3} from '../../t3d/Athlete';
import {floorQuad, textTex, yawAxes} from '../../t3d/telestration3d';
import type {V2, VITimeline} from './analytics.ts';
import {RIM, TH, prevStateAt, stateAt, tickAt, viState, viTimeline} from './analytics.ts';
import type {Cam3} from '../../t3d/camera3d.ts';
import type {Projector, SafeRect} from '../project3d.ts';
import {SAFE_9x16, clampFloorLabel, makeProjector} from '../project3d.ts';
import type {BudgetLayer} from './analytics2.ts';
import {LAYER_PRIORITY, ROLE_WORD, TH2, budgetAt, budgetTrack, rotationTarget, vi2Timeline} from './analytics2.ts';
import type {LabelItem} from './labelLayout.ts';
import {bodyRect, deoverlapLabels} from './labelLayout.ts';

export type VILayer = 'lanes' | 'attention' | 'roles' | 'advantage' | 'closeout' | 'shot' | 'spacing' | 'drive'
  /** Wave C vi2 layers (analytics2.ts) */ | 'screen' | 'pnr' | 'corners' | 'rotations';
export type VI3DProps = {play: Play; pt: number; layers: VILayer[]; yaw?: number; focus?: string[]; maxLanes?: number;
  /** show closed lanes as faint stubs (default false: closed lanes are simply not offered) */ showClosed?: boolean; labels?: boolean;
  /** width / label size multiplier (default 1) */ scale?: number;
  /** integration 2026-12-20 (opt-in): the engine camera of this frame. When given, every floor label is clamped into the
   *  screen safe area (projected box shifted on screen, centre unprojected back to the floor): fixes labels cut off at the
   *  frame edge (LOW MAN). Without cam: unchanged placement. */
  cam?: Cam3; viewW?: number; viewH?: number; safe?: SafeRect;
  /** Wave C vi2 (opt-in, needs cam): screen-space de-overlap of the floor labels (labelLayout.ts). Default false = unchanged. */
  deoverlap?: boolean;
  /** Wave C vi2 (opt-in): "max 2 overlays" budget: of the requested layers, at most `budget` per moment by priority (sticky,
   *  faded). Default undefined = every requested layer, unchanged. */
  budget?: number; budgetPriority?: Partial<Record<BudgetLayer, number>>;
  /** Wave E integ3 (opt-in): when a defender's role (or the shot-window state) changes from one state to another, the OLD ring
   *  fades out over RING_FADE_S (~7 frames at 30 fps) under its own stable key (`role:X4:r~`) while the new one fades in, instead
   *  of vanishing in one frame. Deterministic from (play, pt), no per-frame state. Default false = unchanged output.
   *  Wave F: also the screen rings (approach dashed spot <-> set solid ring, keys `screen:A>B:p~` / `:r~`) and the corner
   *  rings (empty dashed spot <-> filled solid ring, keys `corner:L:e~` / `:r~`). */
  ringFade?: boolean;
  /** Wave F (opt-in, only together with deoverlap + cam): every player's standing body (bodyRect: 0.6 m x 1.95 m box at his live
   *  position) is a de-overlap obstacle, so a floor label overlapping a body slides down the screen in front of his feet
   *  (continuous push, fixed order). Default false = unchanged output. */
  avoidPlayers?: boolean};
/** ring cross-fade length for ringFade (s): 0.25 s = 7.5 frames at 30 fps */
export const RING_FADE_S = 0.25;

export const VI = {gold: '#E8C25A', deepGold: '#C9A24D', white: '#FFFFFF', navy: '#0B1C3D', red: '#E5483A', blue: '#8EC5F0'};
/** size multiplier for widths and labels (set at the start of each VI3D render from props.scale; 1 = court metres as
 *  written, 1.5 = far mobile camera that shows the whole half court) */
let K = 1;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
/** per-layer alpha (budget fade) and label priority, set by on() at the start of each layer block (1 / 0 without budget) */
let LA = 1, LP = 0;
const mat = (color: string, opacity: number, map?: THREE.Texture) => new THREE.MeshBasicMaterial({color, ...(map ? {map} : {}), transparent: true,
  opacity: clamp(opacity * LA), depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});

/** flat floor strip a -> b (width w), optionally dashed, optionally trimmed at both ends */
const strip = (a: V2, b: V2, w0: number, z: number, dash = 0, gap = 0, trimA = 0, trimB = 0): THREE.BufferGeometry => {
  const w = w0 * K;
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const d: V2 = L > 1e-6 ? [(b[0] - a[0]) / L, (b[1] - a[1]) / L] : [1, 0];
  const n: V2 = [-d[1], d[0]];
  const pos: number[] = [], idx: number[] = [];
  const seg = (s0: number, s1: number) => {
    const k = pos.length / 3;
    const P = (s: number, side: number) => W3([a[0] + d[0] * s + n[0] * side * w * 0.5, a[1] + d[1] * s + n[1] * side * w * 0.5, z]);
    pos.push(...P(s0, -1), ...P(s1, -1), ...P(s1, 1), ...P(s0, 1));
    idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  };
  const s0 = trimA, s1 = Math.max(trimA, L - trimB);
  if (dash > 0) for (let s = s0; s < s1; s += dash + gap) seg(s, Math.min(s1, s + dash));
  else if (s1 > s0) seg(s0, s1);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
/** floor ring (annulus), optionally segmented (dashes = number of dashes) */
const ring = (c: V2, r: number, w0: number, z: number, dashes = 0, from = 0, to = Math.PI * 2): THREE.BufferGeometry => {
  const w = w0 * K;
  const pos: number[] = [], idx: number[] = [];
  const N = 72;
  const arc = (a0: number, a1: number) => {
    const m = Math.max(2, Math.ceil(((a1 - a0) / (Math.PI * 2)) * N));
    const k0 = pos.length / 3;
    for (let i = 0; i <= m; i++) {
      const a = a0 + ((a1 - a0) * i) / m;
      pos.push(...W3([c[0] + Math.cos(a) * (r - w / 2), c[1] + Math.sin(a) * (r - w / 2), z]), ...W3([c[0] + Math.cos(a) * (r + w / 2), c[1] + Math.sin(a) * (r + w / 2), z]));
      if (i > 0) { const k = k0 + (i - 1) * 2; idx.push(k, k + 1, k + 3, k, k + 3, k + 2); }
    }
  };
  if (dashes > 0) { const st = (to - from) / dashes; for (let i = 0; i < dashes; i++) arc(from + i * st, from + i * st + st * 0.55); }
  else arc(from, to);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
/** filled floor sector (orientation cone) */
const sector = (c: V2, r: number, a0: number, a1: number, z: number): THREE.BufferGeometry => {
  const pos: number[] = [...W3([c[0], c[1], z])], idx: number[] = [];
  const m = 24;
  for (let i = 0; i <= m; i++) { const a = a0 + ((a1 - a0) * i) / m; pos.push(...W3([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, z])); if (i > 0) idx.push(0, i, i + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};
const tri = (tip: V2, dir: V2, s0: number, z: number): THREE.BufferGeometry => {
  const size = s0 * K;
  const L = Math.hypot(dir[0], dir[1]) || 1;
  const d: V2 = [dir[0] / L, dir[1] / L], n: V2 = [-d[1], d[0]];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([...W3([tip[0], tip[1], z]),
    ...W3([tip[0] - d[0] * size + n[0] * size * 0.55, tip[1] - d[1] * size + n[1] * size * 0.55, z]),
    ...W3([tip[0] - d[0] * size - n[0] * size * 0.55, tip[1] - d[1] * size - n[1] * size * 0.55, z])], 3));
  return g;
};
/** convex hull padded outline (advantage area) */
const hullPts = (ps: V2[]): V2[] => {
  const p = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (p.length < 3) return p;
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};

/** per-render label clamp context (set at the start of each VI3D render, like K) */
let CLAMP: {pr: Projector; safe: SafeRect} | null = null;
type LabelProps = {c: V2; text: string; yaw: number; color: string; a: number; size?: number; z?: number; noClamp?: boolean};
const labelBox = (text: string, size0: number) => { const size = size0 * K; const t = textTex(text, '#FFFFFF', false); return {hw: (size * t.aspect * 0.98 + 0.22) / 2, hh: (size * 1.25) / 2}; };
const Label: React.FC<LabelProps> = ({c: c0, text, yaw, color, a, size: s0 = 0.5, z = 0.018, noClamp}) => {
  const size = s0 * K;
  const {right, up} = yawAxes(yaw);
  const t = textTex(text, color, false);
  const c: V2 = CLAMP && !noClamp ? clampFloorLabel(CLAMP.pr, c0, right as V2, up as V2, (size * t.aspect * 0.98 + 0.22) / 2, (size * 1.25) / 2, z, CLAMP.safe) : c0;
  return (
    <group>
      <mesh geometry={floorQuad(c, right, up, size * t.aspect * 0.98 + 0.22, size * 1.25, z)} material={mat(VI.navy, 0.72 * a)} renderOrder={3} />
      <mesh geometry={floorQuad(c, right, up, size * t.aspect * 0.9, size * 0.9, z + 0.001)} material={mat('#FFFFFF', a, t.tex)} renderOrder={4} />
    </group>
  );
};

const ROLE_TEXT: Record<string, string> = {'low-man': 'LOW MAN', split: 'SPLIT', 'last-man': 'LAST MAN', tag: 'TAG', help: 'HELP',
  'help-the-helper': 'HELP THE HELPER', 'x-out': 'X-OUT', guess: 'GUESS', recover: 'RECOVER', 'on-ball': 'ON BALL'};
const ROLE_COLOR: Record<string, string> = {guess: VI.red, recover: VI.blue, 'x-out': VI.white};

export const VI3D: React.FC<VI3DProps> = ({play, pt, layers: layers0, yaw = 0, focus, maxLanes = 3, showClosed = false, labels = true, scale = 1, cam, viewW = 1080, viewH = 1920, safe, deoverlap = false, budget, budgetPriority, ringFade = false, avoidPlayers = false}) => {
  K = scale;
  LA = 1; LP = 0;
  // budget (opt-in): which requested layers may show at this moment, with their fade
  const bud = budget !== undefined ? budgetAt(budgetTrack(play, layers0 as BudgetLayer[], budget, budgetPriority ?? {}), clamp(pt, 0, play.duration)) : null;
  const layers: VILayer[] = bud ? bud.map((b) => b.layer as VILayer) : layers0;
  const layerAlpha = (l: VILayer) => (bud ? bud.find((b) => b.layer === l)?.alpha ?? 0 : 1);
  CLAMP = cam ? {pr: makeProjector(cam, viewW, viewH), safe: safe ?? (viewW === 1080 && viewH === 1920 ? SAFE_9x16 : {left: viewW * 0.05, top: viewH * 0.06, right: viewW * 0.95, bottom: viewH * 0.9})} : null;
  const tl: VITimeline = React.useMemo(() => viTimeline(play, 30), [play]);
  const t = clamp(pt, 0, play.duration);
  const s = viState(play, t);              // live positions (smooth anchoring)
  const tk = tickAt(tl, t);                // nearest analysed tick (numbers for labels)
  const P = (id: string) => s.pos[id];
  const lbl = labels ? 1 : 0;
  // on(l): is the layer requested (and inside the budget); sets the layer fade LA and the label priority LP for the block
  const on = (l: VILayer) => { const y = layers.includes(l); LA = y ? layerAlpha(l) : 1; LP = (budgetPriority?.[l as BudgetLayer] ?? LAYER_PRIORITY[l as BudgetLayer] ?? 0); return y; };
  const keep = (id: string) => !focus || focus.includes(id);
  const off = (yawDeg: number, along: number): V2 => { const {up} = yawAxes(yawDeg); return [-up[0] * along, -up[1] * along]; }; // toward the camera
  const near = off(yaw, K);
  // label placement: of 4 candidate offsets around an anchor (toward the camera first), the one farthest from every body
  const {right: rgt} = yawAxes(yaw);
  const freeSpot = (c: V2, r: number): V2 => {
    const cands: V2[] = [[near[0] * r, near[1] * r], [rgt[0] * r * 1.3, rgt[1] * r * 1.3], [-rgt[0] * r * 1.3, -rgt[1] * r * 1.3], [-near[0] * r, -near[1] * r]]
      .map((o) => [c[0] + o[0], c[1] + o[1]] as V2);
    const score = (q: V2) => Math.min(...s.off.concat(s.def).map((id) => Math.hypot(P(id)[0] - q[0], P(id)[1] - q[1])));
    // keep the toward-camera spot unless a body stands on it (< 1 m): side spots risk leaving the frame
    if (score(cands[0]) >= 1.0) return cands[0];
    let best = cands[0], bs = score(best);
    for (const q of cands.slice(1)) { const v = score(q); if (v > bs + 0.35) { best = q; bs = v; } }
    return best;
  };
  const els: React.ReactNode[] = [];
  // labels: pushed in place (same tree order as before), recorded for the optional de-overlap pass at the end
  const labelSlots: {i: number; node: React.ReactElement<LabelProps>; prio: number}[] = [];
  const pushLabel = (node: React.ReactElement<LabelProps>) => {
    const n = LA === 1 ? node : React.cloneElement(node, {a: node.props.a * LA});
    labelSlots.push({i: els.length, node: n, prio: LP}); els.push(n);
  };

  // ---------------- passing lanes (actual = solid, potential = dashed by status)
  if (on('lanes')) {
    const keys = Object.keys(tl.tracks).filter((k) => k.startsWith('lane:'));
    const shown = keys.map((k) => ({k, st: stateAt(tl, k, t)})).filter((x) => x.st.alpha > 0.01 && (showClosed || (x.st.state ?? x.st.last) !== 'closed'));
    // the actual pass always; potential lanes ranked by status then clearance, max maxLanes
    const rank: Record<string, number> = {actual: -1, available: 0, threatened: 1, interceptable: 2, closed: 3};
    shown.sort((a, b) => rank[a.st.state ?? a.st.last ?? 'closed'] - rank[b.st.state ?? b.st.last ?? 'closed']);
    for (const {k, st} of shown.slice(0, maxLanes)) {
      const [pa, pr] = k.slice(5).split('>');
      if (!keep(pr) && !keep(pa)) continue;
      const state = st.state ?? st.last ?? 'closed';
      const a = P(pa), b = P(pr);
      const lane = tk.lanes.find((l) => l.passer === pa && l.receiver === pr);
      const color = state === 'actual' ? VI.gold : state === 'available' ? VI.gold : VI.white;
      const al = st.alpha;
      if (state === 'actual') els.push(<mesh key={k} geometry={strip(a, b, 0.2, 0.012, 0, 0, 0.55, 0.55)} material={mat(color, 0.92 * al)} renderOrder={2} />);
      else els.push(<mesh key={k} geometry={strip(a, b, state === 'available' ? 0.13 : 0.1, 0.011, 0.42, 0.26, 0.55, 0.55)} material={mat(color, (state === 'closed' ? 0.25 : 0.78) * al)} renderOrder={2} />);
      const dir: V2 = [b[0] - a[0], b[1] - a[1]];
      const L = Math.hypot(dir[0], dir[1]) || 1;
      els.push(<mesh key={`${k}:h`} geometry={tri([b[0] - (dir[0] / L) * 0.5, b[1] - (dir[1] / L) * 0.5], dir, state === 'actual' ? 0.5 : 0.38, 0.012)} material={mat(color, 0.9 * al)} renderOrder={2} />);
      if (state === 'interceptable' && lane?.interceptAt)
        els.push(<mesh key={`${k}:x`} geometry={ring(lane.interceptAt, 0.32, 0.07, 0.013)} material={mat(VI.white, 0.9 * al)} renderOrder={2} />);
      if (lbl && state !== 'actual') {
        const m: V2 = [a[0] + dir[0] * 0.55, a[1] + dir[1] * 0.55];
        pushLabel(<Label key={`${k}:l`} c={m} text={state === 'available' ? 'OPEN' : state === 'threatened' ? 'RISKY' : state === 'interceptable' ? 'CAN BE PICKED' : 'CLOSED'} yaw={yaw} color={color} a={al * 0.95} size={0.36} />);
      }
    }
  }

  // ---------------- defensive attention = BODY ORIENTATION cone (never gaze)
  if (on('attention')) for (const d of s.def) {
    if (!keep(d)) continue;
    const st = stateAt(tl, `attn:${d}`, t);
    if (st.alpha < 0.01) continue;
    const state = st.state ?? st.last;
    const h = s.heading[d];
    const color = state === 'ball-and-man' ? VI.gold : state === 'ball-only' ? VI.white : VI.red;
    const cone = (TH.attnCone * Math.PI) / 180;
    els.push(<mesh key={`attn:${d}`} geometry={sector(P(d), 1.7, h - cone, h + cone, 0.009)} material={mat(color, 0.2 * st.alpha)} renderOrder={1} />);
    els.push(<mesh key={`attn:${d}:e`} geometry={ring(P(d), 1.7, 0.06, 0.01, 0, h - cone, h + cone)} material={mat(color, 0.75 * st.alpha)} renderOrder={1} />);
    const tip: V2 = [P(d)[0] + Math.cos(h) * 1.25, P(d)[1] + Math.sin(h) * 1.25];
    els.push(<mesh key={`attn:${d}:a`} geometry={strip(P(d), tip, 0.08, 0.011, 0, 0, 0.45, 0.2)} material={mat(color, 0.9 * st.alpha)} renderOrder={2} />);
    els.push(<mesh key={`attn:${d}:t`} geometry={tri(tip, [Math.cos(h), Math.sin(h)], 0.3, 0.011)} material={mat(color, 0.9 * st.alpha)} renderOrder={2} />);
  }

  // ---------------- rotation roles: ring + one-word floor label under the defender
  if (on('roles')) for (const d of s.def) {
    if (!keep(d)) continue;
    const st = stateAt(tl, `role:${d}`, t);
    const role = st.state ?? st.last;
    if (ringFade) {
      // outgoing ring of the previous role (opt-in): fades out while the new role fades in (separate stable key)
      const pv = prevStateAt(tl, `role:${d}`, t, RING_FADE_S);
      if (pv && pv.prev !== 'on-ball' && pv.alpha > 0.01)
        els.push(<mesh key={`role:${d}:r~`} geometry={ring(P(d), 0.62, 0.075, 0.012, pv.prev === 'recover' ? 10 : 0)} material={mat(ROLE_COLOR[pv.prev] ?? VI.gold, 0.95 * pv.alpha)} renderOrder={2} />);
    }
    if (!role || st.alpha < 0.01 || role === 'on-ball') continue;
    const color = ROLE_COLOR[role] ?? VI.gold;
    els.push(<mesh key={`role:${d}:r`} geometry={ring(P(d), 0.62, 0.075, 0.012, role === 'recover' ? 10 : 0)} material={mat(color, 0.95 * st.alpha)} renderOrder={2} />);
    if (lbl) pushLabel(<Label key={`role:${d}:l`} c={freeSpot(P(d), 1.15)} text={ROLE_TEXT[role] ?? role.toUpperCase()} yaw={yaw} color={color} a={st.alpha} size={0.42} />);
  }

  // ---------------- advantage: weak-side / ball-zone numbers (thin padded hull + "2v1"), late defender, committed help
  if (on('advantage')) {
    for (const zone of ['weak', 'ball'] as const) {
      const st = stateAt(tl, `adv:${zone}`, t, 0.3, 0.35);
      if (st.alpha < 0.01) continue;
      const az = tk.adv[zone === 'weak' ? 'weakZone' : 'ballZone'];
      const ids = zone === 'weak' ? [...tk.adv.weakZone.att, ...tk.adv.weakZone.def] : s.off.concat(s.def).filter((q) => Math.hypot(P(q)[0] - s.ball[0], P(q)[1] - s.ball[1]) < TH.numbersR);
      if (ids.length < 2) continue;
      const pts = ids.map(P);
      const c: V2 = [pts.reduce((u, q) => u + q[0], 0) / pts.length, pts.reduce((u, q) => u + q[1], 0) / pts.length];
      const pad = 0.75;
      const pad2 = pts.flatMap((q) => [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [q[0] + Math.cos((i * Math.PI) / 4) * pad, q[1] + Math.sin((i * Math.PI) / 4) * pad] as V2));
      const h = hullPts(pad2);
      h.forEach((q, i) => els.push(<mesh key={`adv:${zone}:${i}`} geometry={strip(q, h[(i + 1) % h.length], 0.06, 0.01, 0.3, 0.18)} material={mat(VI.gold, 0.85 * st.alpha)} renderOrder={2} />));
      for (const o of zone === 'weak' ? tk.adv.weakZone.att : []) els.push(<mesh key={`adv:${zone}:o:${o}`} geometry={ring(P(o), 0.55, 0.08, 0.012)} material={mat(VI.gold, 0.95 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`adv:${zone}:l`} c={c} text={(st.state ?? az.label).replace('v', ' v ')} yaw={yaw} color={VI.gold} a={st.alpha} size={0.75} z={0.02} />);
    }
    for (const l of tk.adv.late) {
      const st = stateAt(tl, `late:${l.defender}`, t);
      if (st.alpha < 0.01) continue;
      els.push(<mesh key={`late:${l.defender}`} geometry={strip(P(l.defender), P(l.attacker), 0.08, 0.011, 0.25, 0.15, 0.5, 0.5)} material={mat(VI.red, 0.9 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`late:${l.defender}:l`} c={[(P(l.defender)[0] + P(l.attacker)[0]) / 2, (P(l.defender)[1] + P(l.attacker)[1]) / 2]} text={`LATE ${l.d.toFixed(1)} M`} yaw={yaw} color={VI.red} a={st.alpha} size={0.36} />);
    }
    for (const c of tk.adv.committedHelp) {
      const st = stateAt(tl, `committed:${c.defender}`, t);
      if (st.alpha < 0.01) continue;
      els.push(<mesh key={`committed:${c.defender}`} geometry={strip(P(c.defender), P(c.leftMan), 0.06, 0.01, 0.2, 0.2, 0.6, 0.6)} material={mat(VI.white, 0.6 * st.alpha)} renderOrder={2} />);
    }
  }

  // ---------------- closeout: recovery path + contest spot + time-to-contest
  if (on('closeout') && tk.closeout) {
    const co = tk.closeout;
    const key = `closeout:${co.defender}>${co.shooter}`;
    const st = stateAt(tl, key, t);
    if (st.alpha > 0.01) {
      const state = st.state ?? st.last;
      const color = state === 'late' ? VI.red : VI.gold;
      const p = P(co.defender), q = P(co.shooter);
      const L = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1;
      const spot: V2 = [q[0] + ((p[0] - q[0]) / L) * TH.contestM, q[1] + ((p[1] - q[1]) / L) * TH.contestM];
      els.push(<mesh key={`${key}:p`} geometry={strip(p, spot, 0.1, 0.011, 0.3, 0.16, 0.45, 0)} material={mat(color, 0.9 * st.alpha)} renderOrder={2} />);
      els.push(<mesh key={`${key}:s`} geometry={ring(spot, 0.3, 0.07, 0.012)} material={mat(color, 0.95 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`${key}:l`} c={freeSpot([(p[0] + spot[0]) / 2, (p[1] + spot[1]) / 2], 1.3)} text={`${co.tContest.toFixed(1)} S TO CONTEST`} yaw={yaw} color={color} a={st.alpha} size={0.36} />);
    }
  }

  // ---------------- shot window: open-space ring around the shooter (radius = nearest defender distance, capped)
  if (on('shot') && tk.shot) {
    const sh = tk.shot;
    const key = `shot:${sh.shooter}`;
    const st = stateAt(tl, key, t);
    if (st.alpha > 0.01) {
      const state = st.state ?? st.last;
      const color = state === 'open' ? VI.gold : VI.white;
      const r = clamp(sh.d, 0.6, 3.0);
      const pv = ringFade ? prevStateAt(tl, key, t, RING_FADE_S) : null;
      if (pv && pv.alpha > 0.01) els.push(<mesh key={`${key}:r~`} geometry={ring(P(sh.shooter), r, pv.prev === 'open' ? 0.09 : 0.06, 0.012, pv.prev === 'contested' ? 16 : 0)} material={mat(pv.prev === 'open' ? VI.gold : VI.white, 0.9 * pv.alpha)} renderOrder={2} />);
      els.push(<mesh key={`${key}:r`} geometry={ring(P(sh.shooter), r, state === 'open' ? 0.09 : 0.06, 0.012, state === 'contested' ? 16 : 0)} material={mat(color, 0.9 * st.alpha)} renderOrder={2} />);
      if (sh.nearest) els.push(<mesh key={`${key}:d`} geometry={strip(P(sh.shooter), P(sh.nearest), 0.05, 0.011, 0.18, 0.12, 0.45, 0.45)} material={mat(VI.white, 0.7 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`${key}:l`} c={freeSpot(P(sh.shooter), (r + 0.55) / K)} text={`${(state ?? '').toUpperCase()} ${sh.d.toFixed(1)} M`} yaw={yaw} color={color} a={st.alpha} size={0.42} />);
    }
  }

  // ---------------- spacing: crowded attacker pairs
  if (on('spacing')) for (const k of Object.keys(tl.tracks).filter((x) => x.startsWith('close:'))) {
    const st = stateAt(tl, k, t);
    if (st.alpha < 0.01) continue;
    const [a, b] = k.slice(6).split('-');
    const da = Math.hypot(P(a)[0] - P(b)[0], P(a)[1] - P(b)[1]);
    els.push(<mesh key={k} geometry={strip(P(a), P(b), 0.08, 0.011, 0.2, 0.12, 0.45, 0.45)} material={mat(VI.white, 0.85 * st.alpha)} renderOrder={2} />);
    for (const id of [a, b]) els.push(<mesh key={`${k}:${id}`} geometry={ring(P(id), 0.55, 0.06, 0.012, 12)} material={mat(VI.white, 0.8 * st.alpha)} renderOrder={2} />);
    if (lbl) pushLabel(<Label key={`${k}:l`} c={[(P(a)[0] + P(b)[0]) / 2 + near[0] * 0.6, (P(a)[1] + P(b)[1]) / 2 + near[1] * 0.6]} text={`CROWDED ${da.toFixed(1)} M`} yaw={yaw} color={VI.white} a={st.alpha} size={0.34} />);
  }

  // ---------------- driving lanes from the ball holder (open = gold dashed, closed = not offered)
  if (on('drive') && s.holder) for (const name of ['rim', 'left', 'right'] as const) {
    const k = `drive:${name}`;
    const st = stateAt(tl, k, t);
    if (st.alpha < 0.01 || (st.state ?? st.last) !== 'open') continue;
    const dl = tk.spacing.drivingLanes.find((d) => d.name === name);
    if (!dl) continue;
    const from = P(s.holder);
    const to: V2 = name === 'rim' ? RIM : dl.to;
    els.push(<mesh key={k} geometry={strip(from, to, 0.5, 0.009, 0, 0, 0.6, 0.2)} material={mat(VI.gold, 0.22 * st.alpha)} renderOrder={1} />);
    els.push(<mesh key={`${k}:e`} geometry={tri(to, [to[0] - from[0], to[1] - from[1]], 0.5, 0.011)} material={mat(VI.gold, 0.85 * st.alpha)} renderOrder={2} />);
  }

  // ---------------- Wave C vi2 layers
  const tl2 = (on('screen') || on('pnr') || on('corners') || on('rotations')) ? vi2Timeline(play, 30) : null;
  if (tl2 && on('screen')) for (const sc of tl2.screens) {
    const k = `screen:${sc.screener}>${sc.user}`;
    const st = stateAt(tl2 as unknown as VITimeline, k, t, 0.15, 0.3);
    if (ringFade) {
      // Wave F (opt-in): outgoing ring of the previous screen state under its own stable key (approach -> set: the dashed
      // POTENTIAL ring on the spot fades out while the solid REAL ring on the screener fades in; set -> approach: reverse)
      const pv = prevStateAt(tl2 as unknown as VITimeline, k, t, RING_FADE_S);
      if (pv && pv.alpha > 0.01) {
        if (pv.prev === 'approach') els.push(<mesh key={`${k}:p~`} geometry={ring(sc.spot, 0.6, 0.06, 0.012, 12)} material={mat(VI.white, 0.8 * pv.alpha)} renderOrder={2} />);
        else els.push(<mesh key={`${k}:r~`} geometry={ring(P(sc.screener), 0.6, 0.075, 0.012)} material={mat(VI.gold, 0.95 * pv.alpha)} renderOrder={2} />);
      }
    }
    if (st.alpha < 0.01) continue;
    const state = st.state ?? st.last;
    const S = P(sc.screener);
    // the bar lies across the user's path: perpendicular to screener -> user's defender
    const D = P(sc.userDef);
    const dx = D[0] - S[0], dy = D[1] - S[1], L = Math.hypot(dx, dy) || 1;
    const n: V2 = [-dy / L, dx / L];
    if (state === 'approach') {
      // POTENTIAL: the screen spot where he is going, dashed outline
      els.push(<mesh key={`${k}:p`} geometry={ring(sc.spot, 0.6, 0.06, 0.012, 12)} material={mat(VI.white, 0.8 * st.alpha)} renderOrder={2} />);
    } else {
      // REAL: solid bar at the screener (the wall), solid ring
      els.push(<mesh key={`${k}:b`} geometry={strip([S[0] + n[0] * 0.75 + (dx / L) * 0.45, S[1] + n[1] * 0.75 + (dy / L) * 0.45], [S[0] - n[0] * 0.75 + (dx / L) * 0.45, S[1] - n[1] * 0.75 + (dy / L) * 0.45], 0.16, 0.013)} material={mat(VI.gold, 0.95 * st.alpha)} renderOrder={2} />);
      els.push(<mesh key={`${k}:r`} geometry={ring(S, 0.6, 0.075, 0.012)} material={mat(VI.gold, 0.95 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`${k}:l`} c={freeSpot(S, 1.2)} text={sc.kind === 'ball' ? 'BALL SCREEN' : 'SCREEN'} yaw={yaw} color={VI.gold} a={st.alpha} size={0.4} />);
    }
  }
  if (tl2 && on('pnr')) for (const r of tl2.pnr) {
    if (!r.coverage || !r.screenerDef) continue;
    const k = `pnr:${r.screener}`;
    const st = stateAt(tl2 as unknown as VITimeline, k, t, 0.2, 0.3);
    if (st.alpha < 0.01) continue;
    const cov = st.state ?? st.last;
    const X5 = P(r.screenerDef), X1 = P(r.handlerDef), H = P(r.handler), S = P(r.screener);
    const a = st.alpha;
    els.push(<mesh key={`${k}:r5`} geometry={ring(X5, 0.62, 0.08, 0.012)} material={mat(VI.gold, 0.95 * a)} renderOrder={2} />);
    if (cov === 'drop') els.push(<mesh key={`${k}:g`} geometry={strip(X5, RIM, 0.08, 0.011, 0.25, 0.16, 0.6, 0.3)} material={mat(VI.gold, 0.8 * a)} renderOrder={2} />);
    if (cov === 'hedge') els.push(<mesh key={`${k}:g`} geometry={strip(X5, S, 0.08, 0.011, 0.25, 0.16, 0.6, 0.6)} material={mat(VI.white, 0.8 * a)} renderOrder={2} />);   // POTENTIAL: the recovery he owes
    if (cov === 'blitz') for (const [j, d] of [X1, X5].entries()) els.push(<mesh key={`${k}:g${j}`} geometry={strip(d, H, 0.11, 0.011, 0, 0, 0.5, 0.5)} material={mat(VI.gold, 0.9 * a)} renderOrder={2} />);
    if (cov === 'switch') {
      els.push(<mesh key={`${k}:g0`} geometry={strip(X1, S, 0.08, 0.011, 0, 0, 0.55, 0.55)} material={mat(VI.white, 0.85 * a)} renderOrder={2} />);
      els.push(<mesh key={`${k}:g1`} geometry={strip(X5, H, 0.08, 0.011, 0, 0, 0.55, 0.55)} material={mat(VI.white, 0.85 * a)} renderOrder={2} />);
    }
    if (cov === 'ice') {
      // POTENTIAL: the side the handler is sent to (baseline), dashed arrow
      const to: V2 = [H[0], Math.max(0.6, H[1] - 2.6)];
      els.push(<mesh key={`${k}:g`} geometry={strip(H, to, 0.09, 0.011, 0.25, 0.16, 0.6, 0.35)} material={mat(VI.gold, 0.85 * a)} renderOrder={2} />);
      els.push(<mesh key={`${k}:gh`} geometry={tri(to, [0, -1], 0.4, 0.011)} material={mat(VI.gold, 0.9 * a)} renderOrder={2} />);
      els.push(<mesh key={`${k}:r1`} geometry={ring(X1, 0.55, 0.06, 0.012)} material={mat(VI.gold, 0.9 * a)} renderOrder={2} />);
    }
    if (lbl) pushLabel(<Label key={`${k}:l`} c={freeSpot(X5, 1.25)} text={(cov ?? '').toUpperCase()} yaw={yaw} color={VI.gold} a={a} size={0.55} />);
  }
  if (tl2 && on('corners')) {
    for (const c of ['L', 'R'] as const) {
      const st = stateAt(tl2 as unknown as VITimeline, `corner:${c}`, t);
      const spot: V2 = c === 'L' ? [-6.55, 1.25] : [6.55, 1.25];
      if (ringFade) {
        // Wave F (opt-in): outgoing corner ring under its own stable key. empty -> filled: the dashed spot ring fades out;
        // filled -> empty: the solid ring fades out on the attacker nearest the corner spot (the one who just left it)
        const pv = prevStateAt(tl2 as unknown as VITimeline, `corner:${c}`, t, RING_FADE_S);
        if (pv && pv.alpha > 0.01) {
          if (pv.prev === 'empty') els.push(<mesh key={`corner:${c}:e~`} geometry={ring(spot, 0.7, 0.07, 0.012, 12)} material={mat(VI.white, 0.85 * pv.alpha)} renderOrder={2} />);
          else if (pv.prev === 'filled') {
            const lf = s.off.reduce((b, o) => (Math.hypot(P(o)[0] - spot[0], P(o)[1] - spot[1]) < Math.hypot(P(b)[0] - spot[0], P(b)[1] - spot[1]) ? o : b), s.off[0]);
            if (lf) els.push(<mesh key={`corner:${c}:r~`} geometry={ring(P(lf), 0.62, 0.075, 0.012)} material={mat(VI.gold, 0.9 * pv.alpha)} renderOrder={2} />);
          }
        }
      }
      if (st.alpha < 0.01) continue;
      const state = st.state ?? st.last;
      // REAL occupant = solid ring on him; POTENTIAL (empty corner that should be filled) = dashed ring on the spot
      const occ = tk.s.off.find((o) => (c === 'L' ? s.pos[o][0] < -5.5 : s.pos[o][0] > 5.5) && s.pos[o][1] < 3.2);
      if (state === 'filled' && occ) els.push(<mesh key={`corner:${c}:r`} geometry={ring(P(occ), 0.62, 0.075, 0.012)} material={mat(VI.gold, 0.9 * st.alpha)} renderOrder={2} />);
      if (state === 'empty') {
        els.push(<mesh key={`corner:${c}:e`} geometry={ring(spot, 0.7, 0.07, 0.012, 12)} material={mat(VI.white, 0.85 * st.alpha)} renderOrder={2} />);
        if (lbl) pushLabel(<Label key={`corner:${c}:l`} c={[spot[0] * 0.86, spot[1] + 1.3]} text="EMPTY CORNER" yaw={yaw} color={VI.white} a={st.alpha} size={0.36} />);
      }
    }
    for (const k of Object.keys(tl2.tracks).filter((x) => x.startsWith('static:'))) {
      const st = stateAt(tl2 as unknown as VITimeline, k, t);
      if (st.alpha < 0.01) continue;
      const id = k.slice(7);
      els.push(<mesh key={k} geometry={ring(P(id), 0.55, 0.06, 0.012, 10)} material={mat(VI.white, 0.85 * st.alpha)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`${k}:l`} c={freeSpot(P(id), 1.1)} text="STATIC" yaw={yaw} color={VI.white} a={st.alpha} size={0.36} />);
    }
  }
  if (tl2 && on('rotations')) for (const d of s.def) {
    if (!keep(d)) continue;
    const st = stateAt(tl2 as unknown as VITimeline, `rotmv:${d}`, t);
    const rs = stateAt(tl, `role:${d}`, t);
    if (st.alpha < 0.01 || rs.alpha < 0.01) continue;
    const role = (rs.state ?? rs.last) as string;
    const row = tk.roles.find((x) => x.defender === d);
    const tg = row && row.primary === role ? rotationTarget(row.primary, row.why) : undefined;
    if (!tg || !['tag', 'x-out', 'help-the-helper'].includes(role)) continue;
    const real = (st.state ?? st.last) === 'real';
    const a = Math.min(st.alpha, rs.alpha);
    const A = P(d), B = P(tg);
    const dir: V2 = [B[0] - A[0], B[1] - A[1]];
    const L = Math.hypot(dir[0], dir[1]) || 1;
    // REAL rotation (he is moving to his new man) = solid gold arrow; POTENTIAL (assigned, not moving yet) = dashed white
    els.push(<mesh key={`rot:${d}`} geometry={strip(A, B, real ? 0.12 : 0.09, 0.011, real ? 0 : 0.3, real ? 0 : 0.18, 0.55, 0.75)} material={mat(real ? VI.gold : VI.white, 0.9 * a)} renderOrder={2} />);
    els.push(<mesh key={`rot:${d}:h`} geometry={tri([B[0] - (dir[0] / L) * 0.7, B[1] - (dir[1] / L) * 0.7], dir, 0.4, 0.012)} material={mat(real ? VI.gold : VI.white, 0.9 * a)} renderOrder={2} />);
    if (lbl && !layers.includes('roles')) pushLabel(<Label key={`rot:${d}:l`} c={freeSpot(A, 1.15)} text={ROLE_WORD[role] ?? role.toUpperCase()} yaw={yaw} color={real ? VI.gold : VI.white} a={a} size={0.42} />);
  }
  void TH2;

  // ---------------- optional screen-space de-overlap of every label (fixed order, continuous push: no frame-to-frame jumps)
  if (deoverlap && CLAMP && labelSlots.length > 1) {
    const {right: rr, up: uu} = yawAxes(yaw);
    const items: LabelItem[] = labelSlots.map(({node, prio}) => {
      const p = node.props;
      return {key: String(node.key), c: p.c, right: rr as V2, up: uu as V2, ...labelBox(p.text, p.size ?? 0.5), z: p.z ?? 0.018, prio};
    });
    const obstacles = avoidPlayers ? s.off.concat(s.def).map((id) => bodyRect(CLAMP!.pr, P(id))).filter((r): r is NonNullable<typeof r> => !!r) : undefined;
    const pos = deoverlapLabels(CLAMP.pr, items, CLAMP.safe, obstacles ? {obstacles} : {});
    for (const sl of labelSlots) els[sl.i] = React.cloneElement(sl.node, {c: pos[String(sl.node.key)] ?? sl.node.props.c, noClamp: true});
  }
  LA = 1;
  return <group>{els}</group>;
};
