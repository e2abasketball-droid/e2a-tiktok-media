// E2A INNOVATION LAB S2 (2026-12-21) - TEAM B "vis3": world-space renderers of the next-generation layers.
//
// <VIS3D play pt layers variant yaw cam/> goes INSIDE a Scene3D (like <VI3D/>). Everything is anchored on the floor at the
// REAL live positions at play time pt; WHAT is drawn comes from the pure analytics (space.ts, layers.ts) and, for
// categorical states, from the memoised hysteresis timeline (vis3Timeline) with stable React keys. Pure function of
// (play, pt): seeking / freezing / rewinding gives the same picture. Max 2 layers are honoured (owner rule: max 2 overlays).
// POTENTIAL = dashed / thin, REAL = solid. Red ONLY for measured defensive errors (layer 'error').
// Opt-in Lab file: no engine file imports it.
import React from 'react';
import * as THREE from 'three';
import type {Play} from '../../tactical/play.ts';
import {W3} from '../../t3d/Athlete';
import {floorQuad, textTex, yawAxes} from '../../t3d/telestration3d';
import type {V2} from '../vi/analytics.ts';
import {viState} from '../vi/analytics.ts';
import type {Cam3} from '../../t3d/camera3d.ts';
import {SAFE_9x16, clampFloorLabel, makeProjector} from '../project3d.ts';
import type {Projector, SafeRect} from '../project3d.ts';
import type {SpaceField} from './space.ts';
import {SP, contours, spaceField, useful} from './space.ts';
import type {SpotTarget} from './layers.ts';
import {cutSpace, gaugeTrack, influenceCones, mismatches, spotlightAt, vis3StateAt, vis3Timeline, wedgePhase} from './layers.ts';
import type {LabelItem} from '../vi/labelLayout.ts';
import {layoutVis3Labels, layoutVis3LabelsNear, vis3LabelPrio} from './labels.ts';
import type {HoldOpts} from './hold.ts';
import {heldGroup, heldStateAt, holdTrack} from './hold.ts';

export type Vis3Layer = 'space' | 'spotlight' | 'superiority' | 'mismatch' | 'gauge' | 'wedge' | 'cones' | 'cut' | 'error' | 'window';
export type Vis3Variant = 'A' | 'B' | 'C' | 'D';
export type VIS3DProps = {play: Play; pt: number; layers: Vis3Layer[];
  /** visual treatment per layer (A/B/C comparison); default A */ variant?: Partial<Record<Vis3Layer, Vis3Variant>>;
  yaw?: number; scale?: number; cam?: Cam3; viewW?: number; viewH?: number; safe?: SafeRect;
  /** spotlight target (player id or court area) */ spot?: SpotTarget;
  /** gauge pair [a, b] */ pair?: [string, string];
  /** only these players for cones / errors (focus) */ focus?: string[];
  labels?: boolean;
  /** vis3int (opt-in, needs cam): screen-space de-overlap of the floor labels (vi/labelLayout.ts). Absent = off = as before. */
  deoverlap?: boolean;
  /** vis3int (opt-in, with deoverlap): every player's standing body is an obstacle, labels slide off the bodies. */
  avoidPlayers?: boolean;
  /** vis3polish (opt-in, with deoverlap): no room below -> nearest free side slot before going up (labels.ts deoverlapNear). */
  nearLabels?: boolean;
  /** vis3polish (opt-in): minimum hold / hysteresis of the superiority group (hold.ts). true = defaults. Absent = as before. */
  supHold?: boolean | HoldOpts;
  /** vis3polish (opt-in): global opacity multiplier 0..1 of the whole layer (cross-fade at a shot.vis3 change). Absent = 1. */
  fade?: number};

export const C3 = {gold: '#E8C25A', deepGold: '#C9A24D', white: '#FFFFFF', navy: '#0B1C3D', red: '#E5483A'};
let K = 1;
let FADE = 1; // vis3polish: layer opacity multiplier (1 = unchanged output)
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (a: number, b: number, x: number) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
const mat = (color: string, opacity: number, map?: THREE.Texture, additive = false, fade = FADE) => new THREE.MeshBasicMaterial({color, ...(map ? {map} : {}), transparent: true,
  opacity: clamp(opacity * fade), depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  ...(additive ? {blending: THREE.AdditiveBlending} : {})});
const geo = (pos: number[], idx: number[]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return g; };

// ---------------------------------------------------------------- floor primitives (court metres -> W3)
const strip = (a: V2, b: V2, w0: number, z: number, dash = 0, gap = 0, trimA = 0, trimB = 0) => {
  const w = w0 * K, L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const d: V2 = L > 1e-6 ? [(b[0] - a[0]) / L, (b[1] - a[1]) / L] : [1, 0], n: V2 = [-d[1], d[0]];
  const pos: number[] = [], idx: number[] = [];
  const seg = (s0: number, s1: number) => {
    const k = pos.length / 3;
    const P = (s: number, side: number) => W3([a[0] + d[0] * s + n[0] * side * w * 0.5, a[1] + d[1] * s + n[1] * side * w * 0.5, z]);
    pos.push(...P(s0, -1), ...P(s1, -1), ...P(s1, 1), ...P(s0, 1)); idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  };
  const s0 = trimA, s1 = Math.max(trimA, L - trimB);
  if (dash > 0) for (let s = s0; s < s1; s += dash + gap) seg(s, Math.min(s1, s + dash)); else if (s1 > s0) seg(s0, s1);
  return geo(pos, idx);
};
const segs = (list: [V2, V2][], w0: number, z: number) => {
  const w = w0 * K, pos: number[] = [], idx: number[] = [];
  for (const [a, b] of list) {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n: V2 = [-(b[1] - a[1]) / L, (b[0] - a[0]) / L];
    // extend each segment by half a width so the polyline has no gaps at the joints
    const e: V2 = [(b[0] - a[0]) / L * w * 0.5, (b[1] - a[1]) / L * w * 0.5];
    const k = pos.length / 3;
    const P = (p: V2, s: number, side: number) => W3([p[0] + e[0] * s + n[0] * side * w * 0.5, p[1] + e[1] * s + n[1] * side * w * 0.5, z]);
    pos.push(...P(a, -1, -1), ...P(b, 1, -1), ...P(b, 1, 1), ...P(a, -1, 1)); idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  return geo(pos, idx);
};
const ring = (c: V2, r: number, w0: number, z: number, dashes = 0, from = 0, to = Math.PI * 2) => {
  const w = w0 * K, pos: number[] = [], idx: number[] = [];
  const arc = (a0: number, a1: number) => {
    const m = Math.max(2, Math.ceil(((a1 - a0) / (Math.PI * 2)) * 80)), k0 = pos.length / 3;
    for (let i = 0; i <= m; i++) {
      const a = a0 + ((a1 - a0) * i) / m;
      pos.push(...W3([c[0] + Math.cos(a) * (r - w / 2), c[1] + Math.sin(a) * (r - w / 2), z]), ...W3([c[0] + Math.cos(a) * (r + w / 2), c[1] + Math.sin(a) * (r + w / 2), z]));
      if (i > 0) { const k = k0 + (i - 1) * 2; idx.push(k, k + 1, k + 3, k, k + 3, k + 2); }
    }
  };
  if (dashes > 0) { const st = (to - from) / dashes; for (let i = 0; i < dashes; i++) arc(from + i * st, from + i * st + st * 0.55); } else arc(from, to);
  return geo(pos, idx);
};
const disc = (c: V2, r: number, z: number) => sector(c, r, 0, Math.PI * 2, z);
const sector = (c: V2, r: number, a0: number, a1: number, z: number, r0 = 0) => {
  const pos: number[] = [], idx: number[] = [], m = 40;
  for (let i = 0; i <= m; i++) {
    const a = a0 + ((a1 - a0) * i) / m;
    pos.push(...W3([c[0] + Math.cos(a) * r0, c[1] + Math.sin(a) * r0, z]), ...W3([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, z]));
    if (i > 0) { const k = (i - 1) * 2; idx.push(k, k + 1, k + 3, k, k + 3, k + 2); }
  }
  return geo(pos, idx);
};
const tri = (tip: V2, dir: V2, s0: number, z: number) => {
  const size = s0 * K, L = Math.hypot(dir[0], dir[1]) || 1, d: V2 = [dir[0] / L, dir[1] / L], n: V2 = [-d[1], d[0]];
  return geo([...W3([tip[0], tip[1], z]), ...W3([tip[0] - d[0] * size + n[0] * size * 0.55, tip[1] - d[1] * size + n[1] * size * 0.55, z]),
    ...W3([tip[0] - d[0] * size - n[0] * size * 0.55, tip[1] - d[1] * size - n[1] * size * 0.55, z])], [0, 1, 2]);
};
/** filled convex polygon (fan) */
const poly = (ps: V2[], z: number) => { const pos = ps.flatMap((p) => W3([p[0], p[1], z])); const idx: number[] = []; for (let i = 1; i < ps.length - 1; i++) idx.push(0, i, i + 1); return geo(pos, idx); };
export const hull = (ps: V2[]): V2[] => {
  const p = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (p.length < 3) return p;
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};
const padded = (pts: V2[], pad: number) => hull(pts.flatMap((q) => Array.from({length: 16}, (_, i) => [q[0] + Math.cos((i * Math.PI) / 8) * pad, q[1] + Math.sin((i * Math.PI) / 8) * pad] as V2)));

// ---------------------------------------------------------------- textures from the space field
const GOLD_RGB = [232, 194, 90];
/** RGBA DataTexture over the field grid: alpha = f(cell). LinearFilter -> a soft continuous light field. */
const fieldTex = (f: {nx: number; ny: number}, alphaOf: (i: number) => number, rgb = GOLD_RGB) => {
  const data = new Uint8Array(f.nx * f.ny * 4);
  for (let i = 0; i < f.nx * f.ny; i++) { data[i * 4] = rgb[0]; data[i * 4 + 1] = rgb[1]; data[i * 4 + 2] = rgb[2]; data[i * 4 + 3] = Math.round(clamp(alphaOf(i)) * 255); }
  const t = new THREE.DataTexture(data, f.nx, f.ny, THREE.RGBAFormat);
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
};
const fieldQuad = (f: SpaceField, z: number) => floorQuad([f.x0 + (f.nx * f.cell) / 2, f.y0 + (f.ny * f.cell) / 2], [1, 0], [0, 1], f.nx * f.cell, f.ny * f.cell, z);
/** soft "useful space" weight: 1 inside the arc, fading to 0 at useR and toward the sidelines/endline */
const usefulW = (f: SpaceField, i: number) => {
  const c: V2 = [f.x0 + ((i % f.nx) + 0.5) * f.cell, f.y0 + (Math.floor(i / f.nx) + 0.5) * f.cell];
  if (!useful(c)) return 0;
  return smooth(0.35, 0.9, c[1]) * smooth(7.35, 6.9, Math.abs(c[0])) * smooth(SP.useR, SP.useR - 0.9, Math.hypot(c[0], c[1] - 1.575));
};

// ---------------------------------------------------------------- label (navy plate + white/gold text, clamped on screen)
let CL: {pr: Projector; safe: SafeRect} | null = null;
type LabelProps = {c: V2; text: string; yaw: number; color: string; a: number; size?: number; z?: number; plate?: boolean; plateColor?: string; noClamp?: boolean;
  /** vis3polish: scale / fade captured when the label was pushed (Label renders after its parent; two VIS3D can co-exist) */ k?: number; f?: number};
/** floor half-extents of a label (same box as the plate drawn by <Label/>) */
const labelBox = (text: string, s0: number) => { const size = s0 * K, t = textTex(text, '#FFFFFF', false); return {hw: (size * t.aspect * 0.98 + 0.22) / 2, hh: (size * 1.25) / 2}; };
const Label: React.FC<LabelProps> = ({c: c0, text, yaw, color, a, size: s0 = 0.5, z = 0.02, plate = true, plateColor = C3.navy, noClamp, k, f}) => {
  const ff = f ?? FADE;
  const size = s0 * (k ?? K), {right, up} = yawAxes(yaw), t = textTex(text, color, false);
  const c: V2 = CL && !noClamp ? clampFloorLabel(CL.pr, c0, right as V2, up as V2, (size * t.aspect * 0.98 + 0.22) / 2, (size * 1.25) / 2, z, CL.safe) : c0;
  return (
    <group>
      {plate && <mesh geometry={floorQuad(c, right, up, size * t.aspect * 0.98 + 0.22, size * 1.25, z)} material={mat(plateColor, (plateColor === C3.navy ? 0.74 : 0.9) * a, undefined, false, ff)} renderOrder={5} />}
      <mesh geometry={floorQuad(c, right, up, size * t.aspect * 0.9, size * 0.9, z + 0.001)} material={mat('#FFFFFF', a, t.tex, false, ff)} renderOrder={6} />
    </group>
  );
};

// ---------------------------------------------------------------- spotlight shader (floor dim with a soft hole)
const spotMat = (c: V2, r0: number, r1: number, a: number, col = C3.navy) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  uniforms: {uc: {value: new THREE.Vector2(c[0], -c[1])}, r0: {value: r0}, r1: {value: r1}, ua: {value: a * FADE}, col: {value: new THREE.Color(col)}},
  vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: 'uniform vec2 uc; uniform float r0; uniform float r1; uniform float ua; uniform vec3 col; varying vec3 vW; void main(){ float d = distance(vW.xz, uc); gl_FragColor = vec4(col, ua * smoothstep(r0, r1, d)); }',
});
/** vertical light shaft (open cone), alpha fading with height: cinematic "follow spot" (variant C) */
const shaftMat = (a: number) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
  uniforms: {ua: {value: a * FADE}, col: {value: new THREE.Color('#FFF1C9')}},
  vertexShader: 'varying float vh; void main(){ vh = uv.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform float ua; uniform vec3 col; varying float vh; void main(){ gl_FragColor = vec4(col * ua * (1.0 - vh) * (1.0 - vh), 1.0); }',
});

const WORD: Record<string, string> = {'help-late': 'HELP LATE', 'too-deep': 'TOO DEEP'};

export const VIS3D: React.FC<VIS3DProps> = ({play, pt, layers: layers0, variant = {}, yaw = 0, scale = 1, cam, viewW = 1080, viewH = 1920, safe, spot, pair, focus, labels = true, deoverlap = false, avoidPlayers = false, nearLabels = false, supHold, fade}) => {
  K = scale;
  FADE = fade === undefined ? 1 : clamp(fade);
  const layers = layers0.slice(0, 2); // owner rule: max 2 tactical overlays at once
  CL = cam ? {pr: makeProjector(cam, viewW, viewH), safe: safe ?? (viewW === 1080 && viewH === 1920 ? SAFE_9x16 : {left: viewW * 0.05, top: viewH * 0.06, right: viewW * 0.95, bottom: viewH * 0.9})} : null;
  const t = clamp(pt, 0, play.duration);
  const tl = React.useMemo(() => vis3Timeline(play, 15), [play]);
  const holdKey = supHold ? JSON.stringify(supHold === true ? {} : supHold) : '';
  const supHeld = React.useMemo(() => (holdKey ? holdTrack(tl.tracks.sup ?? [], tl.hz, JSON.parse(holdKey) as HoldOpts) : null), [tl, holdKey]);
  const s = viState(play, t);
  const P = (id: string) => s.pos[id];
  const keep = (id: string) => !focus || focus.includes(id);
  const {up} = yawAxes(yaw);
  const toCam = (c: V2, d: number): V2 => [c[0] - up[0] * d * K, c[1] - up[1] * d * K];
  const v = (l: Vis3Layer) => variant[l] ?? 'A';
  const els: React.ReactNode[] = [];
  const lbl = labels;
  // labels are pushed in place (same tree order as before) and recorded for the optional de-overlap pass at the end
  const labelSlots: {i: number; node: React.ReactElement<LabelProps>}[] = [];
  const pushLabel = (node0: React.ReactElement<LabelProps>) => { const node = React.cloneElement(node0, {k: K, f: FADE}); labelSlots.push({i: els.length, node}); els.push(node); };

  // ================= open-space map
  if (layers.includes('space')) {
    const f = spaceField(s);
    const va = v('space');
    if (va === 'A') {
      // floor light field: only offence space, intensity from the arrival-time margin (seconds), no rainbow
      // + a light navy veil on DEFENCE-controlled useful space, so the gold reads on the light wood (contrast, not colour)
      const veil = fieldTex(f, (i) => smooth(-0.05, -0.6, f.m[i]) * usefulW(f, i) * 0.3, [11, 28, 61]);
      els.push(<mesh key="space:veil" geometry={fieldQuad(f, 0.005)} material={mat('#FFFFFF', 1, veil)} renderOrder={1} />);
      const tex = fieldTex(f, (i) => smooth(0.05, 0.8, f.m[i]) * usefulW(f, i) * 0.78);
      els.push(<mesh key="space:glow" geometry={fieldQuad(f, 0.006)} material={mat('#FFFFFF', 1, tex)} renderOrder={1} />);
    } else if (va === 'D') {
      // round 2 (from the A/B/C sheet): gold open-space EDGE only (margin 0.5 s) + a faint gold fill inside, no white frontier
      const tex = fieldTex(f, (i) => smooth(0.4, 0.9, f.m[i]) * usefulW(f, i) * 0.28);
      els.push(<mesh key="space:fill" geometry={fieldQuad(f, 0.006)} material={mat('#FFFFFF', 1, tex)} renderOrder={1} />);
      els.push(<mesh key="space:c1" geometry={segs(contours(f, 0.5), 0.08, 0.009)} material={mat(C3.gold, 0.95)} renderOrder={2} />);
    } else if (va === 'B') {
      // contour lines: the control frontier (margin 0) thin white + the open-space edge (margin 0.5 s) gold
      els.push(<mesh key="space:c0" geometry={segs(contours(f, 0), 0.045, 0.008)} material={mat(C3.white, 0.55)} renderOrder={1} />);
      els.push(<mesh key="space:c1" geometry={segs(contours(f, 0.5), 0.07, 0.009)} material={mat(C3.gold, 0.95)} renderOrder={2} />);
    } else {
      // dot field: halftone dots every 0.5 m, radius from the margin (offence space only)
      const pos: number[] = [], idx: number[] = [];
      for (let iy = 1; iy < f.ny; iy += 2) for (let ix = 1; ix < f.nx; ix += 2) {
        const i = iy * f.nx + ix, w = smooth(0.05, 0.9, f.m[i]) * usefulW(f, i);
        if (w < 0.05) continue;
        const c: V2 = [f.x0 + ix * f.cell, f.y0 + iy * f.cell], r = 0.05 + 0.13 * w, k0 = pos.length / 3;
        pos.push(...W3([c[0], c[1], 0.008]));
        for (let j = 0; j <= 10; j++) { const a = (j / 10) * Math.PI * 2; pos.push(...W3([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, 0.008])); if (j > 0) idx.push(k0, k0 + j, k0 + j + 1); }
      }
      els.push(<mesh key="space:dots" geometry={geo(pos, idx)} material={mat(C3.gold, 0.9)} renderOrder={1} />);
    }
  }

  // ================= spotlight / isolation (variant B is the 2D <Spot2D/>: here only A and C)
  if (layers.includes('spotlight') && spot && v('spotlight') !== 'B') {
    const {c, r} = spotlightAt(s, spot);
    els.push(<mesh key="spot:dim" geometry={floorQuad([0, 7], [1, 0], [0, 1], 60, 60, 0.004)} material={spotMat(c, r, r + 1.2, 0.72)} renderOrder={1} />);
    if (v('spotlight') === 'D') els.push(<mesh key="spot:ring" geometry={ring(c, r, 0.06, 0.01)} material={mat(C3.gold, 0.9)} renderOrder={2} />);
    if (v('spotlight') === 'C') {
      els.push(<mesh key="spot:ring" geometry={ring(c, r, 0.06, 0.01)} material={mat(C3.gold, 0.9)} renderOrder={2} />);
      const g = new THREE.CylinderGeometry(r * 0.35, r, 6, 48, 1, true);
      g.translate(0, 3, 0);
      const w = W3([c[0], c[1], 0]);
      els.push(<mesh key="spot:shaft" geometry={g} position={w} material={shaftMat(0.16)} renderOrder={3} />);
    }
  }

  // ================= numerical superiority bubble
  if (layers.includes('superiority')) {
    let st: {state: string | null; alpha: number; last: string | null} = vis3StateAt(tl, 'sup', t, 0.3, 0.35);
    let lab = st.state ?? st.last;
    const tk = tl.ticks[Math.round(t * tl.hz)] ?? tl.ticks[tl.n - 1];
    let sup = tk.sup ?? tl.ticks.slice(0, Math.round(t * tl.hz)).reverse().find((x) => x.sup)?.sup;
    let la = 1; // label alpha factor (vis3polish: dims, never to 0, while the held group changes its label)
    if (supHeld) {
      const hs = heldStateAt(supHeld, tl.hz, t, 0.3, 0.35);
      st = hs; lab = hs.state ?? hs.last; la = 0.35 + 0.65 * hs.swapAlpha;
      sup = heldGroup(tl.ticks.map((x) => x.sup), lab, Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)))) ?? undefined;
    }
    if (lab && st.alpha > 0.01 && sup) {
      const a = st.alpha, att = sup.att.map(P), def = sup.def.map(P);
      const cA: V2 = [att.reduce((u, q) => u + q[0], 0) / att.length, att.reduce((u, q) => u + q[1], 0) / att.length];
      const txt = lab.replace('v', ' v ');
      const va = v('superiority');
      if (va === 'A') {
        const h = padded([...att, ...def], 0.8);
        els.push(<mesh key="sup:fill" geometry={poly(h, 0.006)} material={mat(C3.gold, 0.16 * a)} renderOrder={1} />);
        els.push(<mesh key="sup:edge" geometry={segs(h.map((q, i) => [q, h[(i + 1) % h.length]] as [V2, V2]), 0.06, 0.008)} material={mat(C3.gold, 0.85 * a)} renderOrder={2} />);
        if (lbl) pushLabel(<Label key="sup:l" c={toCam(cA, 1.6)} text={txt} yaw={yaw} color={C3.gold} a={a * la} size={0.8} />);
      } else if (va === 'B') {
        for (let i = 0; i < att.length; i++) for (let j = i + 1; j < att.length; j++)
          els.push(<mesh key={`sup:link:${sup.att[i]}-${sup.att[j]}`} geometry={strip(att[i], att[j], 0.1, 0.009, 0, 0, 0.6, 0.6)} material={mat(C3.gold, 0.9 * a)} renderOrder={2} />);
        sup.att.forEach((o) => els.push(<mesh key={`sup:o:${o}`} geometry={ring(P(o), 0.55, 0.08, 0.01)} material={mat(C3.gold, 0.95 * a)} renderOrder={2} />));
        sup.def.forEach((d) => els.push(<mesh key={`sup:d:${d}`} geometry={ring(P(d), 0.55, 0.05, 0.01, 12)} material={mat(C3.white, 0.75 * a)} renderOrder={2} />));
        if (lbl) pushLabel(<Label key="sup:l" c={toCam(cA, 1.6)} text={txt} yaw={yaw} color={C3.gold} a={a * la} size={0.62} />);
      } else {
        // C: rings only + a big floor numeral without a plate
        sup.att.forEach((o) => els.push(<mesh key={`sup:o:${o}`} geometry={disc(P(o), 0.6, 0.007)} material={mat(C3.gold, 0.35 * a)} renderOrder={1} />));
        sup.def.forEach((d) => els.push(<mesh key={`sup:d:${d}`} geometry={ring(P(d), 0.6, 0.05, 0.01, 12)} material={mat(C3.white, 0.7 * a)} renderOrder={2} />));
        if (lbl) pushLabel(<Label key="sup:l" c={toCam(cA, 1.9)} text={txt} yaw={yaw} color={C3.gold} a={a * la} size={1.25} plate={false} />);
      }
    }
  }

  // ================= mismatch tag (play.bodies only)
  // one label at most (the mismatch whose attacker is nearest the ball); the others keep their rings only (no stacked tags)
  const mmAll = layers.includes('mismatch') ? mismatches(play, s) : [];
  const mmLabel = mmAll.slice().sort((x, y) => Math.hypot(P(x.attacker)[0] - s.ball[0], P(x.attacker)[1] - s.ball[1]) - Math.hypot(P(y.attacker)[0] - s.ball[0], P(y.attacker)[1] - s.ball[1]) || x.defender.localeCompare(y.defender))[0]?.defender;
  for (const m of mmAll) {
    const st = vis3StateAt(tl, `mm:${m.defender}`, t);
    if (st.alpha < 0.01) continue;
    const a = st.alpha;
    els.push(<mesh key={`mm:${m.defender}:r`} geometry={ring(P(m.defender), 0.6, 0.07, 0.01)} material={mat(C3.white, 0.9 * a)} renderOrder={2} />);
    els.push(<mesh key={`mm:${m.defender}:o`} geometry={ring(P(m.attacker), 0.6, 0.09, 0.01)} material={mat(C3.gold, 0.95 * a)} renderOrder={2} />);
    const cm = Math.round(Math.abs(m.dh) * 100);
    if (lbl && m.defender === mmLabel) pushLabel(<Label key={`mm:${m.defender}:l`} c={toCam(P(m.attacker), 1.25)} text={m.kind === 'size' ? `SIZE +${cm} CM` : `SPEED · BIG ON GUARD`} yaw={yaw} color={C3.gold} a={a} size={0.42} />);
  }

  // ================= distance gauge (live metres)
  if (layers.includes('gauge') && pair) {
    const [ga, gb] = pair, A = P(ga), B = P(gb);
    const tr = gaugeTrack(play, ga, gb, 30);
    const val = tr[Math.max(0, Math.min(tr.length - 1, Math.round(t * 30)))];
    els.push(<mesh key="gauge:bar" geometry={strip(A, B, 0.06, 0.009, 0, 0, 0.62, 0.62)} material={mat(C3.white, 0.9)} renderOrder={2} />);
    const L = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, n: V2 = [-(B[1] - A[1]) / L, (B[0] - A[0]) / L];
    for (const [key, p, sgn] of [['a', A, 1], ['b', B, -1]] as const) {
      const q: V2 = [p[0] + ((B[0] - A[0]) / L) * 0.62 * sgn, p[1] + ((B[1] - A[1]) / L) * 0.62 * sgn];
      els.push(<mesh key={`gauge:tick:${key}`} geometry={strip([q[0] - n[0] * 0.22, q[1] - n[1] * 0.22], [q[0] + n[0] * 0.22, q[1] + n[1] * 0.22], 0.06, 0.009)} material={mat(C3.white, 0.9)} renderOrder={2} />);
    }
    if (lbl) pushLabel(<Label key="gauge:l" c={[(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]} text={`${val.toFixed(1)} M`} yaw={yaw} color={C3.white} a={1} size={0.5} />);
  }

  // ================= screen angle wedge
  if (layers.includes('wedge')) tl.wedges.forEach((w, wi) => {
    const ph = wedgePhase(w.screen, t);
    if (!ph) return;
    const key = `wedge:${w.screen.screener}>${w.screen.user}@${wi}`;
    const sp = P(w.screen.screener);
    const r = 1.6;
    const aU = Math.atan2(w.userDir[1], w.userDir[0]), aD = Math.atan2(w.defDir[1], w.defDir[0]);
    let d = aD - aU; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    const a0 = d >= 0 ? aU : aD, a1 = a0 + Math.abs(d);
    const age = ph === 'real' ? clamp((t - w.screen.tSet) / 0.25) : clamp((t - (w.screen.tSet - 0.6)) / 0.25);
    const real = ph === 'real' && t >= w.screen.tGo;
    const col = w.inWay ? C3.gold : C3.white;
    if (real) els.push(<mesh key={`${key}:f`} geometry={sector(sp, r, a0, a1, 0.007)} material={mat(col, 0.22 * age)} renderOrder={1} />);
    els.push(<mesh key={`${key}:u`} geometry={strip(sp, [sp[0] + w.userDir[0] * r * 1.25, sp[1] + w.userDir[1] * r * 1.25], 0.08, 0.009, real ? 0 : 0.25, real ? 0 : 0.15, 0.35, 0)} material={mat(C3.gold, 0.95 * age)} renderOrder={2} />);
    els.push(<mesh key={`${key}:d`} geometry={strip(sp, [sp[0] + w.defDir[0] * r * 1.25, sp[1] + w.defDir[1] * r * 1.25], 0.06, 0.009, 0.22, 0.14, 0.35, 0)} material={mat(C3.white, 0.85 * age)} renderOrder={2} />);
    els.push(<mesh key={`${key}:arc`} geometry={ring(sp, r * 0.8, 0.05, 0.009, 0, a0, a1)} material={mat(col, 0.9 * age)} renderOrder={2} />);
    if (lbl && real) pushLabel(<Label key={`${key}:l`} c={toCam(sp, 1.3)} text={`${w.angle}°${w.inWay ? ' · IN THE WAY' : ''}`} yaw={yaw} color={col} a={age} size={0.42} />);
  });

  // ================= help / influence cones (body orientation only)
  if (layers.includes('cones')) for (const cn of influenceCones(s)) {
    if (!keep(cn.defender)) continue;
    const a0 = cn.heading - cn.half, a1 = cn.heading + cn.half, va = v('cones');
    const k = `cone:${cn.defender}`;
    if (va === 'A') {
      els.push(<mesh key={`${k}:f`} geometry={sector(cn.c, cn.r, a0, a1, 0.006, 0.35)} material={mat(C3.white, 0.2)} renderOrder={1} />);
      els.push(<mesh key={`${k}:e`} geometry={ring(cn.c, cn.r, 0.05, 0.008, 0, a0, a1)} material={mat(C3.white, 0.7)} renderOrder={2} />);
    } else if (va === 'B') {
      els.push(<mesh key={`${k}:e`} geometry={ring(cn.c, cn.r, 0.07, 0.008, 0, a0, a1)} material={mat(C3.white, 0.9)} renderOrder={2} />);
      const tip: V2 = [cn.c[0] + Math.cos(cn.heading) * (cn.r - 0.05), cn.c[1] + Math.sin(cn.heading) * (cn.r - 0.05)];
      els.push(<mesh key={`${k}:h`} geometry={strip(cn.c, tip, 0.05, 0.008, 0.16, 0.12, 0.4, 0.1)} material={mat(C3.white, 0.7)} renderOrder={2} />);
    } else {
      for (let j = 0; j < 4; j++) els.push(<mesh key={`${k}:g${j}`} geometry={sector(cn.c, cn.r * (1 - j * 0.22), a0, a1, 0.006 + j * 0.0005, 0.35)} material={mat(C3.gold, 0.09)} renderOrder={1} />);
    }
  }

  // ================= cut: space created (delta of the space map) + cutter lane
  if (layers.includes('cut')) {
    const cut = tl.cuts.find((c) => t >= c.t0 && t <= c.t1 + 0.8);
    if (cut) {
      const cs = cutSpace(play, cut, t);
      const a = clamp((t - cut.t0) / 0.25) * clamp((cut.t1 + 0.8 - t) / 0.3);
      const f = cs.now, cp = P(cut.cutter);
      const tex = fieldTex(f, (i) => {
        if (cs.d[i] !== 1) return 0;
        const c: V2 = [f.x0 + ((i % f.nx) + 0.5) * f.cell, f.y0 + (Math.floor(i / f.nx) + 0.5) * f.cell];
        return (Math.hypot(c[0] - cp[0], c[1] - cp[1]) <= 1.6 ? 0.25 : 0.6) * a;
      });
      els.push(<mesh key={`cut:${cut.cutter}@${cut.t0}:glow`} geometry={fieldQuad(f, 0.006)} material={mat('#FFFFFF', 1, tex)} renderOrder={1} />);
      // traveled path (solid) since the cut started, then the next 0.5 s (dashed = potential)
      const pts: V2[] = [], fut: V2[] = [];
      for (let u = cut.t0; u <= t; u += 0.1) pts.push(viState(play, u, (_p, id, _t, fr) => fr.players[id].facing).pos[cut.cutter]);
      pts.push(cp);
      for (let u = t; u <= Math.min(play.duration, t + 0.5); u += 0.1) fut.push(viState(play, u, (_p, id, _t, fr) => fr.players[id].facing).pos[cut.cutter]);
      els.push(<mesh key={`cut:${cut.cutter}@${cut.t0}:path`} geometry={segs(pts.slice(1).map((q, i) => [pts[i], q] as [V2, V2]), 0.1, 0.01)} material={mat(C3.gold, 0.9 * a)} renderOrder={2} />);
      if (fut.length > 1) els.push(<mesh key={`cut:${cut.cutter}@${cut.t0}:fut`} geometry={strip(fut[0], fut[fut.length - 1], 0.07, 0.01, 0.2, 0.14, 0.5, 0)} material={mat(C3.gold, 0.7 * a)} renderOrder={2} />);
      if (lbl && cs.created >= 1) {
        // label at the centroid of the space created away from the cutter
        let sx = 0, sy = 0, n = 0;
        for (let i = 0; i < cs.d.length; i++) if (cs.d[i] === 1) { const c: V2 = [f.x0 + ((i % f.nx) + 0.5) * f.cell, f.y0 + (Math.floor(i / f.nx) + 0.5) * f.cell]; if (Math.hypot(c[0] - cp[0], c[1] - cp[1]) > 1.6) { sx += c[0]; sy += c[1]; n++; } }
        if (n) pushLabel(<Label key={`cut:${cut.cutter}@${cut.t0}:l`} c={[sx / n, sy / n]} text={`+${Math.round(cs.created)} M² OPEN`} yaw={yaw} color={C3.gold} a={a} size={0.45} />);
      }
    }
  }

  // ================= positioning errors (RED, measured against a rule)
  if (layers.includes('error')) {
    const tk = tl.ticks[Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)))];
    for (const d of s.def) {
      if (!keep(d)) continue;
      const st = vis3StateAt(tl, `err:${d}`, t);
      if (st.alpha < 0.01) continue;
      const e = tk.err.find((x) => x.defender === d);
      const a = st.alpha;
      els.push(<mesh key={`err:${d}:r`} geometry={ring(P(d), 0.62, 0.09, 0.011)} material={mat(C3.red, 0.95 * a)} renderOrder={2} />);
      if (e) els.push(<mesh key={`err:${d}:l2`} geometry={strip(P(d), e.ref, 0.07, 0.01, 0.22, 0.14, 0.62, e.rule === 'too-deep' ? 0.62 : 0.1)} material={mat(C3.red, 0.85 * a)} renderOrder={2} />);
      if (e?.rule === 'help-late') els.push(<mesh key={`err:${d}:spot`} geometry={ring(e.ref, 0.35, 0.05, 0.011, 10)} material={mat(C3.red, 0.85 * a)} renderOrder={2} />);
      if (lbl) pushLabel(<Label key={`err:${d}:t`} c={toCam(P(d), 1.2)} text={e ? e.text : WORD[st.last ?? ''] ?? 'ERROR'} yaw={yaw} color={C3.white} plateColor={C3.red} a={a} size={0.42} />);
    }
  }

  // ================= post-screen advantage window (time window + gap)
  if (layers.includes('window')) tl.windows.forEach((w, wi) => {
    if (t < w.t0 - 0.05 || t > w.t1 + 0.35) return;
    const key = `win:${w.user}@${wi}`;
    const a = clamp((t - w.t0 + 0.05) / 0.2) * clamp((w.t1 + 0.35 - t) / 0.35);
    const u = P(w.user);
    const ss = viState(play, t);
    const nd = s.def.slice().sort((x, y) => Math.hypot(ss.pos[x][0] - u[0], ss.pos[x][1] - u[1]) - Math.hypot(ss.pos[y][0] - u[0], ss.pos[y][1] - u[1]))[0];
    const gap = Math.hypot(P(nd)[0] - u[0], P(nd)[1] - u[1]);
    const left = clamp((w.t1 - t) / Math.max(0.1, w.dur));
    // remaining time as a closing arc (clockwise from the top of the screen)
    const top = Math.atan2(up[1], up[0]);
    els.push(<mesh key={`${key}:bg`} geometry={ring(u, 0.85, 0.05, 0.01)} material={mat(C3.white, 0.3 * a)} renderOrder={2} />);
    if (left > 0.01) els.push(<mesh key={`${key}:arc`} geometry={ring(u, 0.85, 0.11, 0.011, 0, top - left * Math.PI * 2, top)} material={mat(C3.gold, 0.95 * a)} renderOrder={3} />);
    els.push(<mesh key={`${key}:gap`} geometry={strip(u, P(nd), 0.05, 0.009, 0.2, 0.14, 0.9, 0.6)} material={mat(C3.white, 0.75 * a)} renderOrder={2} />);
    if (lbl) pushLabel(<Label key={`${key}:l`} c={toCam(u, 1.45)} text={`WINDOW ${w.dur.toFixed(1)} S · ${gap.toFixed(1)} M`} yaw={yaw} color={C3.gold} a={a} size={0.42} />);
  });

  // ================= optional screen-space label layout (fixed order, continuous push: no frame-to-frame jumps)
  if (deoverlap && CL && labelSlots.length > (avoidPlayers ? 0 : 1)) {
    const {right: rr, up: uu} = yawAxes(yaw);
    const items: LabelItem[] = labelSlots.map(({node}) => ({key: String(node.key), c: node.props.c, right: rr as V2, up: uu as V2,
      ...labelBox(node.props.text, node.props.size ?? 0.5), z: node.props.z ?? 0.02, prio: vis3LabelPrio(String(node.key), layers)}));
    const pos = (nearLabels ? layoutVis3LabelsNear : layoutVis3Labels)(CL.pr, items, CL.safe, avoidPlayers ? {bodies: s.off.concat(s.def).map(P)} : {});
    for (const sl of labelSlots) els[sl.i] = React.cloneElement(sl.node, {c: pos[String(sl.node.key)] ?? sl.node.props.c, noClamp: true});
  }

  return <group>{els}</group>;
};

/** variant B of the spotlight: a SCREEN-SPACE vignette centred on the projected target (dims players too). Render it as a 2D
 *  sibling AFTER the Scene3D, with the same camera. */
export const Spot2D: React.FC<{play: Play; pt: number; spot: SpotTarget; cam: Cam3; W: number; H: number; dim?: number}> = ({play, pt, spot, cam, W, H, dim = 0.74}) => {
  const s = viState(play, clamp(pt, 0, play.duration));
  const {c, r} = spotlightAt(s, spot);
  const pr = makeProjector(cam, W, H);
  const p0 = pr.project([c[0], c[1], 0.9]);
  const pr1 = pr.project([c[0] + r, c[1], 0.9]), pr2 = pr.project([c[0], c[1] + r, 0.9]);
  const rad = Math.max(60, Math.hypot(pr1.x - p0.x, pr1.y - p0.y), Math.hypot(pr2.x - p0.x, pr2.y - p0.y)) * 1.25;
  return <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${p0.x}px ${p0.y}px, rgba(5,10,21,0) ${rad}px, rgba(5,10,21,${dim}) ${rad * 1.6}px)`}} />;
};
