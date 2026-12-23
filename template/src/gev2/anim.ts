// E2A Graphics Engine V2: loader and sampler of the baked animation format e2a.anim/v1 (docs/graphics-engine-v2/CONTRACTS.md).
// Everything the renderer knows about bodies and ball comes from this file, whatever engine produced it.
import React from 'react';
import * as THREE from 'three';
import {continueRender, delayRender, staticFile} from 'remotion';
import offRig from '../t3d/realism-v3-2/rigs/e2a-off-v32.rig.json';
import {drapeAt, drapeOf} from './cloth';
import type {Drape} from './cloth';
import defRig from '../t3d/realism-v3-2/rigs/e2a-def-v32.rig.json';

export type V3 = [number, number, number];
export type RigBone = {name: string; parent: string | null; head: number[]; tail: number[]; R: number[]};
export type RigDesc = {bones: RigBone[]; restJoints: Record<string, number[]>; H: number};
export const RIGS: Record<string, RigDesc> = {'e2a-off-v32': offRig as unknown as RigDesc, 'e2a-def-v32': defRig as unknown as RigDesc};

type Rle = [number, string | null][];
export type PlayerTrack = {id: string; team: 'O' | 'X'; rig: string; sc: number; q: Int16Array; hips: Float32Array; feet: Float32Array;
  morphNames: string[]; morph: Float32Array; cloth: Float32Array; tags?: Rle; /** weights / 255 of the hand shapes (CONTRACTS.md 1b) */ hands?: Record<string, Uint8Array>; /** simulated cloth (cloth.ts, CONTRACTS.md 1d) */ drape?: Drape};
export type Anim = {play: string; engine: string; fps: number; n: number; duration: number; bones: string[]; players: Record<string, PlayerTrack>;
  ball: {pos: Float32Array; holder: Rle; flight: Rle; state?: Rle; spin?: Float32Array}; extra?: Record<string, unknown>};

const bytes = (s: string) => {
  const b = atob(s);
  const u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return u.buffer;
};
const f32 = (s: string | undefined, n: number) => (s ? new Float32Array(bytes(s)) : new Float32Array(n));

export const parseAnim = (d: any): Anim => {
  if (d.schema !== 'e2a.anim/v1') throw new Error(`gev2: unknown animation schema ${d.schema}`);
  const players: Record<string, PlayerTrack> = {};
  for (const [id, p] of Object.entries(d.players as Record<string, any>)) {
    const mn = (p.morphNames ?? []) as string[];
    players[id] = {id, team: p.team, rig: p.rig, sc: p.sc, q: new Int16Array(bytes(p.q)), hips: f32(p.hips, d.n * 3), feet: f32(p.feet, d.n * 8), morphNames: mn,
      morph: f32(p.morph, mn.length * d.n), cloth: f32(p.cloth, d.n * 12), tags: p.tags, drape: drapeOf(p.drape),
      hands: p.hands ? Object.fromEntries(Object.entries(p.hands as Record<string, string>).map(([k, v]) => [k, new Uint8Array(bytes(v))])) : undefined};
  }
  return {play: d.play, engine: d.engine, fps: d.fps, n: d.n, duration: d.duration, bones: d.bones, players,
    ball: {pos: f32(d.ball.pos, d.n * 3), holder: d.ball.holder, flight: d.ball.flight, state: d.ball.state, spin: d.ball.spin ? f32(d.ball.spin, 0) : undefined}, extra: d.extra};
};

const cache = new Map<string, Promise<Anim>>();
export const loadAnim = (src: string) => {
  let p = cache.get(src);
  if (!p) {
    p = fetch(src.startsWith('http') ? src : staticFile(src)).then((r) => {
      if (!r.ok) throw new Error(`gev2: animation ${src} -> HTTP ${r.status}`);
      return r.json();
    }).then(parseAnim);
    cache.set(src, p);
  }
  return p;
};

/** all animation files of a clip, loaded once per tab; the frame is held until they are committed */
export const useAnims = (srcs: string[]): Record<string, Anim> | null => {
  const key = [...new Set(srcs)].sort().join('|');
  const [state, setState] = React.useState<{key: string; anims: Record<string, Anim>} | null>(null);
  const [h] = React.useState(() => delayRender(`gev2 animation ${key}`));
  React.useEffect(() => {
    let on = true;
    const list = key.split('|').filter(Boolean);
    Promise.all(list.map(loadAnim)).then((as) => { if (on) setState({key, anims: Object.fromEntries(list.map((s, i) => [s, as[i]]))}); });
    return () => { on = false; };
  }, [key]);
  React.useEffect(() => { if (state && state.key === key) continueRender(h); }, [state, key, h]);
  return state && state.key === key ? state.anims : null;
};

// ---------------------------------------------------------------- sampling (play space in, three.js space out)
/** play space (x, y, z up) -> three.js (x, z, -y) */
export const P3 = (p: ArrayLike<number>, o = 0): V3 => [p[o], p[o + 2], -p[o + 1]];
const clampFrame = (a: Anim, t: number) => {
  const f = Math.max(0, Math.min(a.n - 1, t * a.fps));
  const i = Math.min(a.n - 2, Math.floor(f));
  return {i: Math.max(0, i), u: a.n < 2 ? 0 : f - Math.max(0, i)};
};
export const lerp3 = (arr: Float32Array, i: number, u: number, stride = 3, off = 0): V3 => {
  const a = i * stride + off, b = a + stride;
  return [arr[a] + (arr[b] - arr[a]) * u, arr[a + 1] + (arr[b + 1] - arr[a + 1]) * u, arr[a + 2] + (arr[b + 2] - arr[a + 2]) * u];
};
const rleAt = (r: Rle | undefined, f: number) => {
  let v: string | null = null;
  for (const [i, x] of r ?? []) {
    if (i > f) break;
    v = x;
  }
  return v;
};

export type Pose2 = {quats: THREE.Quaternion[]; hips: V3; morph: Record<string, number>; cloth: number[]; feet: number[]};
const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
/** world rotation of every bone in three.js space, hips in PLAY space, at play time t */
export const poseOf = (a: Anim, id: string, t: number): Pose2 => {
  const p = a.players[id];
  const {i, u} = clampFrame(a, t);
  const B = a.bones.length;
  const quats: THREE.Quaternion[] = [];
  for (let b = 0; b < B; b++) {
    const o = (i * B + b) * 4, o2 = o + B * 4;
    qa.set(p.q[o], p.q[o + 2], -p.q[o + 1], p.q[o + 3]).normalize();
    if (u > 1e-4) {
      qb.set(p.q[o2], p.q[o2 + 2], -p.q[o2 + 1], p.q[o2 + 3]).normalize();
      qa.slerp(qb, u);
    }
    quats.push(qa.clone());
  }
  const morph: Record<string, number> = {};
  p.morphNames.forEach((n, k) => { const o = k * a.n + i; morph[n] = p.morph[o] + (p.morph[Math.min(o + 1, (k + 1) * a.n - 1)] - p.morph[o]) * u; });
  const cloth: number[] = [], feet: number[] = [];
  for (let k = 0; k < 12; k++) cloth.push(p.cloth[i * 12 + k] + (p.cloth[(i + 1) * 12 + k] - p.cloth[i * 12 + k]) * u);
  if (p.drape) drapeAt(p.drape, i + u, cloth);
  for (let k = 0; k < 8; k++) feet.push(p.feet[i * 8 + k] + (p.feet[(i + 1) * 8 + k] - p.feet[i * 8 + k]) * u);
  return {quats, hips: lerp3(p.hips, i, u), morph, cloth, feet};
};
export const hipsAt = (a: Anim, id: string, t: number): V3 => { const {i, u} = clampFrame(a, t); return lerp3(a.players[id].hips, i, u); };
/** ball radius and gravity of the baked flights (tools/gev2/ball/common.py) */
const BALL_R = 0.121, G = 9.81;
type Hit = {t: number; p: V3; /** speed at the floor, m/s */ v: number};
const hitCache = new WeakMap<Anim, Map<number, Hit>>();
/** floor contacts by the sample they follow. The file has 60 samples a second and a bounce falls between two of them: without its exact second (events
    `bounce` and `floor` of extra.ball) the ball would turn round in the air, up to 5 cm over the boards */
const hitsOf = (a: Anim) => {
  let m = hitCache.get(a);
  if (m) return m;
  hitCache.set(a, (m = new Map()));
  const P = a.ball.pos, ev = ((a.extra as {ball?: {events?: {k: string; t: number; p?: number[]}[]}} | undefined)?.ball?.events ?? []);
  for (const e of ev) {
    if (e.k !== 'bounce' && e.k !== 'floor') continue;
    const x = e.t * a.fps, i = Math.floor(x), u = x - i;
    if (i < 0 || i > a.n - 2 || u < 1e-3 || u > 1 - 1e-3) continue;                       // on a sample: the file already has it
    const z0 = P[i * 3 + 2], z1 = P[i * 3 + 5], q = lerp3(P, i, u);
    if (Math.min(z0, z1) > BALL_R + 0.16) continue;                                      // an event that is not at the floor: leave the file alone
    m.set(i, {t: e.t, p: [e.p?.[0] ?? q[0], e.p?.[1] ?? q[1], BALL_R], v: Math.max(0, z0 - BALL_R) / Math.max(1e-3, u / a.fps)});
  }
  return m;
};
export const ballAt = (a: Anim, t: number): V3 => {
  const {i, u} = clampFrame(a, t), h = hitsOf(a).get(i);
  if (!h) return lerp3(a.ball.pos, i, u);
  const s = Math.max(0, Math.min(a.duration, t)), before = s < h.t, t0 = before ? i / a.fps : h.t, t1 = before ? h.t : (i + 1) / a.fps, o = (before ? i : i + 1) * 3;
  const S: V3 = [a.ball.pos[o], a.ball.pos[o + 1], a.ball.pos[o + 2]], A = before ? S : h.p, B = before ? h.p : S, k = Math.max(0, Math.min(1, (s - t0) / (t1 - t0)));
  return [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, A[2] + (B[2] - A[2]) * k + 0.5 * G * (t1 - t0) ** 2 * k * (1 - k)];      // two pieces of free fall that meet on the floor
};
/** how flat the ball is at a play second (0 = round, 0.03 = 3 % lower): only while it is on the floor, about 10 ms to each side */
export const squashAt = (a: Anim, t: number): number => {
  const m = hitsOf(a), f = Math.floor(t * a.fps);
  for (let i = f - 1; i <= f + 1; i++) {
    const h = m.get(i);
    if (h) { const d = Math.abs(t - h.t) / 0.011; if (d < 1) return Math.min(0.045, 0.0065 * h.v) * (1 - d * d); }
  }
  return 0;
};
export const holderAt = (a: Anim, t: number) => rleAt(a.ball.holder, Math.round(t * a.fps));
export const flightAt = (a: Anim, t: number) => rleAt(a.ball.flight, Math.round(t * a.fps));

/** joint positions (play space) by forward kinematics, for anything that must follow the DRAWN body */
export const headsOf = (rig: RigDesc, order: string[], pose: Pose2, sc: number): Record<string, V3> => {
  const by = new Map(rig.bones.map((b) => [b.name, b] as const));
  const out: Record<string, THREE.Vector3> = {};
  const v = new THREE.Vector3(), r = new THREE.Quaternion();
  const get = (n: string): THREE.Vector3 => {
    if (out[n]) return out[n];
    const b = by.get(n)!;
    if (!b.parent) return (out[n] = new THREE.Vector3(...P3(pose.hips)));
    const p = by.get(b.parent)!;
    const pp = get(p.name);
    r.set(p.R[0], p.R[2], -p.R[1], p.R[3]).normalize().invert();
    v.set(...P3([b.head[0] - p.head[0], b.head[1] - p.head[1], b.head[2] - p.head[2]])).multiplyScalar(sc).applyQuaternion(r).applyQuaternion(pose.quats[order.indexOf(p.name)]);
    return (out[n] = pp.clone().add(v));
  };
  for (const b of rig.bones) get(b.name);
  return Object.fromEntries(Object.entries(out).map(([k, w]) => [k, [w.x, -w.z, w.y] as V3]));
};
