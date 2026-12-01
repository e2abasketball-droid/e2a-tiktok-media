// E2A DECISION LENS + BRANCH FORK (2026-12-01, HORNS defensive reads). Two opt-in ov3 types, pure functions of
// (play, play time pt, age), so slow motion, freezes and rewinds carry them like every other overlay. Everything is
// read from the LIVE tracks of the play being drawn: a graphic can never sit where the player is not.
//
//   decisionLens {player, threats: [a, b], keys?: [shotSec, emph, commit][], color?}
//       the one defender who must read the play. A thin red reticle ring locks on him (four ticks turn slowly while he
//       is undecided, they stop and close in when he commits); two floor tethers run from his REAL position to his two
//       responsibilities (e.g. the roller and the corner shooter), both thin and neutral while he is undecided.
//       keys switch, at shot seconds: `emph` = the responsibility the narration points at (gold flow toward it);
//       `commit` = the responsibility he actually moved to (that tether turns solid RED with chevrons: his commitment;
//       the other one turns GOLD: what he leaves behind). Keys are written by the edit generator from the validator's
//       truth windows (x2_stays / x2_tag), so the lens never claims a choice the simulation did not make. While he moves
//       faster than 0.9 m/s a short red arrow shows the direction he is really travelling.
//   branchFork {at, options: [{id, to, label}], active?: id, color?}
//       the decision point on the floor (the defender's spot at the decision frame): one short arrow per possible
//       answer with a small floor label. `active` lights the branch being played, the other stays as a dashed ghost,
//       so a replay reads as "same play, the defender chose differently".
import React from 'react';
import * as THREE from 'three';
import type {V2} from '../tactical/geometry.ts';
import type {Play} from '../tactical/play.ts';
import {posAt} from '../tactical/play.ts';
import {W3} from './Athlete';
import {floorQuad, yawAxes} from './telestration3d';

export type DecisionOv =
  | {type: 'decisionLens'; player: string; threats: [string, string]; keys?: [number, string | null, string | null][]; color?: string}
  | {type: 'branchFork'; at: V2; options: {id: string; to: V2; label?: string}[]; active?: string | null; labelYaw?: number};

const RED = '#E5483A';
const GOLD = '#F2C76A';
const WHITE = '#FFFFFF';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const mat = (color: string, opacity: number, additive = false) =>
  new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, ...(additive ? {blending: THREE.AdditiveBlending} : {})});
const P = (play: Play, id: string, t: number): V2 => posAt(play.tracks[id], clamp(t, 0, play.duration));

/** flat floor strip a -> b (width w), optionally dashed (dash, gap in metres, phase moves the pattern) */
const strip = (a: V2, b: V2, w: number, z: number, dash = 0, gap = 0, phase = 0) => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const g = new THREE.BufferGeometry();
  if (L < 1e-3) return g;
  const d: V2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L];
  const n: V2 = [-d[1] * w / 2, d[0] * w / 2];
  const segs: [number, number][] = [];
  if (!dash) segs.push([0, L]);
  else {
    const per = dash + gap;
    for (let s = -((phase % per) + per) % per; s < L; s += per) segs.push([Math.max(0, s), Math.min(L, s + dash)]);
  }
  const pos: number[] = [];
  const idx: number[] = [];
  segs.filter(([s0, s1]) => s1 > s0).forEach(([s0, s1], k) => {
    const p0: V2 = [a[0] + d[0] * s0, a[1] + d[1] * s0];
    const p1: V2 = [a[0] + d[0] * s1, a[1] + d[1] * s1];
    pos.push(...W3([p0[0] + n[0], p0[1] + n[1], z]), ...W3([p0[0] - n[0], p0[1] - n[1], z]), ...W3([p1[0] + n[0], p1[1] + n[1], z]), ...W3([p1[0] - n[0], p1[1] - n[1], z]));
    const o = k * 4;
    idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2);
  });
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
};

/** flat chevron (V) at p pointing along d */
const chevron = (p: V2, d: V2, s: number, w: number, z: number) => {
  const n: V2 = [-d[1], d[0]];
  const tip: V2 = [p[0] + d[0] * s * 0.5, p[1] + d[1] * s * 0.5];
  const l: V2 = [p[0] - d[0] * s * 0.5 + n[0] * s * 0.6, p[1] - d[1] * s * 0.5 + n[1] * s * 0.6];
  const r: V2 = [p[0] - d[0] * s * 0.5 - n[0] * s * 0.6, p[1] - d[1] * s * 0.5 - n[1] * s * 0.6];
  const g1 = strip(l, tip, w, z);
  const g2 = strip(r, tip, w, z);
  const pos = [...(g1.getAttribute('position').array as Float32Array), ...(g2.getAttribute('position').array as Float32Array)];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex([0, 1, 2, 1, 3, 2, 4, 5, 6, 5, 7, 6]);
  return g;
};

/** flat triangle arrowhead */
const head = (tip: V2, d: V2, s: number, z: number) => {
  const n: V2 = [-d[1], d[0]];
  const pts: V2[] = [tip, [tip[0] - d[0] * s + n[0] * s * 0.55, tip[1] - d[1] * s + n[1] * s * 0.55], [tip[0] - d[0] * s - n[0] * s * 0.55, tip[1] - d[1] * s - n[1] * s * 0.55]];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flatMap((q) => W3([q[0], q[1], z])), 3));
  g.setIndex([0, 1, 2]);
  return g;
};

const labelTex = (() => {
  const cache = new Map<string, {tex: THREE.Texture; aspect: number}>();
  return (text: string, color: string) => {
    const k = `${text}|${color}`;
    if (cache.has(k)) return cache.get(k)!;
    const c = document.createElement('canvas');
    const g = c.getContext('2d')!;
    g.font = '400 120px Anton, Impact, sans-serif';
    const w = Math.ceil(g.measureText(text).width) + 60;
    c.width = w;
    c.height = 170;
    g.font = '400 120px Anton, Impact, sans-serif';
    g.fillStyle = 'rgba(11,28,61,0.82)';
    g.beginPath();
    g.roundRect(0, 0, w, 170, 26);
    g.fill();
    g.fillStyle = color;
    g.textBaseline = 'middle';
    g.fillText(text, 30, 92);
    const tex = new THREE.CanvasTexture(c);
    tex.anisotropy = 4;
    const v = {tex, aspect: w / 170};
    cache.set(k, v);
    return v;
  };
})();

export const Decision3D: React.FC<{play: Play; pt: number; o: DecisionOv & {age: number; dur: number}; a: number}> = ({play, pt, o, a}) => {
  if (o.type === 'decisionLens') {
    const p = P(play, o.player, pt);
    const pb = P(play, o.player, pt - 0.1);
    const v: V2 = [(p[0] - pb[0]) / 0.1, (p[1] - pb[1]) / 0.1];
    const sp = Math.hypot(v[0], v[1]);
    let emph: string | null = null;
    let commit: string | null = null;
    let since = o.age;
    for (const [t0, e, c] of o.keys ?? []) {
      if (o.age >= t0) {
        emph = e;
        commit = c;
        since = o.age - t0;
      }
    }
    const col = o.color ?? RED;
    const els: React.ReactNode[] = [];
    // reticle: ring + four ticks (turn while undecided, close in on commitment)
    const lock = commit ? eo(since / 0.3) : 0;
    const rr = 0.78 - 0.14 * lock;
    const rot = commit ? 0 : o.age * 0.9;
    els.push(<mesh key="rg" position={W3([p[0], p[1], 0.02])} rotation={[-Math.PI / 2, 0, 0]} material={mat(col, 0.9 * a)}><ringGeometry args={[rr - 0.035, rr, 64]} /></mesh>);
    els.push(<mesh key="rgf" position={W3([p[0], p[1], 0.019])} rotation={[-Math.PI / 2, 0, 0]} material={mat(col, 0.1 * a)}><circleGeometry args={[rr - 0.035, 48]} /></mesh>);
    for (let k = 0; k < 4; k++) {
      const ang = rot + (k * Math.PI) / 2;
      const d: V2 = [Math.cos(ang), Math.sin(ang)];
      const r0 = rr + 0.08;
      const r1 = rr + 0.3 - 0.1 * lock;
      els.push(<mesh key={`t${k}`} geometry={strip([p[0] + d[0] * r0, p[1] + d[1] * r0], [p[0] + d[0] * r1, p[1] + d[1] * r1], 0.07, 0.021)} material={mat(col, 0.95 * a)} />);
    }
    // tethers to both responsibilities (live positions)
    o.threats.forEach((tid, j) => {
      const q = P(play, tid, pt);
      const L = Math.hypot(q[0] - p[0], q[1] - p[1]);
      if (L < 1.0) return;
      const d: V2 = [(q[0] - p[0]) / L, (q[1] - p[1]) / L];
      const a0: V2 = [p[0] + d[0] * (rr + 0.12), p[1] + d[1] * (rr + 0.12)];
      const a1: V2 = [q[0] - d[0] * 0.62, q[1] - d[1] * 0.62];
      const isC = commit === tid;
      const isOpp = commit !== null && commit !== tid;
      const isE = !commit && emph === tid;
      const c = isC ? col : isOpp || isE ? GOLD : WHITE;
      const op = (isC ? 0.95 : isOpp ? 0.95 : isE ? 0.9 : 0.72) * a;
      const w = isC || isOpp ? 0.12 : isE ? 0.11 : 0.08;
      const flow = (isE || isOpp ? o.age * 1.6 : 0);
      els.push(<mesh key={`l${j}`} geometry={isC ? strip(a0, a1, w, 0.022) : strip(a0, a1, w, 0.022, 0.32, 0.2, -flow)} material={mat(c, op)} />);
      if (isOpp || isE) els.push(<mesh key={`lg${j}`} geometry={strip(a0, a1, w * 3.2, 0.018)} material={mat(c, 0.12 * a, true)} />);
      if (isC) {
        // chevrons running toward the responsibility he committed to
        const n = Math.max(1, Math.floor(L / 1.1));
        for (let k = 0; k < n; k++) {
          const u = ((k + (o.age * 1.4) % 1) / n);
          const cp: V2 = [a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u];
          els.push(<mesh key={`c${j}${k}`} geometry={chevron(cp, d, 0.34, 0.06, 0.024)} material={mat(col, 0.95 * a * Math.sin(Math.PI * clamp(u)))} />);
        }
      }
      // end bead under the responsibility
      els.push(<mesh key={`b${j}`} position={W3([q[0], q[1], 0.02])} rotation={[-Math.PI / 2, 0, 0]} material={mat(c, op)}><ringGeometry args={[0.56, 0.6 + (isOpp ? 0.05 : 0), 48]} /></mesh>);
    });
    // real direction of travel
    if (sp > 0.9) {
      const d: V2 = [v[0] / sp, v[1] / sp];
      const s0: V2 = [p[0] + d[0] * (rr + 0.1), p[1] + d[1] * (rr + 0.1)];
      const len = 0.35 + Math.min(0.75, sp * 0.16);
      const s1: V2 = [s0[0] + d[0] * len, s0[1] + d[1] * len];
      const k = clamp((sp - 0.9) / 0.6);
      els.push(<mesh key="mv" geometry={strip(s0, s1, 0.1, 0.025)} material={mat(col, 0.95 * a * k)} />);
      els.push(<mesh key="mh" geometry={head([s1[0] + d[0] * 0.22, s1[1] + d[1] * 0.22], d, 0.3, 0.025)} material={mat(col, 0.95 * a * k)} />);
    }
    return <group>{els}</group>;
  }
  // branchFork
  const els: React.ReactNode[] = [];
  const grow = eo(o.age / 0.4);
  o.options.forEach((op, j) => {
    const L = Math.hypot(op.to[0] - o.at[0], op.to[1] - o.at[1]);
    if (L < 0.2) return;
    const d: V2 = [(op.to[0] - o.at[0]) / L, (op.to[1] - o.at[1]) / L];
    const on = o.active == null || o.active === op.id;
    const lit = o.active === op.id;
    const s0: V2 = [o.at[0] + d[0] * 0.75, o.at[1] + d[1] * 0.75];
    const s1: V2 = [s0[0] + d[0] * (L - 0.75) * grow, s0[1] + d[1] * (L - 0.75) * grow];
    const c = lit ? RED : WHITE;
    const op_ = (lit ? 0.95 : on ? 0.82 : 0.35) * a;
    els.push(<mesh key={`f${j}`} geometry={lit ? strip(s0, s1, 0.13, 0.023) : strip(s0, s1, 0.1, 0.023, 0.26, 0.16)} material={mat(c, op_)} />);
    els.push(<mesh key={`h${j}`} geometry={head([s1[0] + d[0] * 0.26, s1[1] + d[1] * 0.26], d, 0.34, 0.023)} material={mat(c, op_)} />);
    if (op.label && grow > 0.85) {
      const t = labelTex(op.label, lit ? '#FF7A6B' : '#FFFFFF');
      const h = 0.55;
      const {right, up} = yawAxes(o.labelYaw ?? 0);
      const c0: V2 = [s1[0] + d[0] * 0.75, s1[1] + d[1] * 0.75];
      const g = floorQuad(c0, right, up, h * t.aspect, h, 0.026);
      els.push(<mesh key={`lb${j}`} geometry={g} material={new THREE.MeshBasicMaterial({map: t.tex, transparent: true, opacity: (lit ? 1 : on ? 0.8 : 0.45) * a * clamp((grow - 0.85) / 0.15), depthWrite: false, toneMapped: false, side: THREE.DoubleSide})} />);
    }
  });
  els.push(<mesh key="dot" position={W3([o.at[0], o.at[1], 0.022])} rotation={[-Math.PI / 2, 0, 0]} material={mat(WHITE, 0.5 * a)}><ringGeometry args={[0.66, 0.7, 48]} /></mesh>);
  return <group>{els}</group>;
};
