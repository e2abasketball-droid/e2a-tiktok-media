// E2A Graphics Engine V2, cameras: what a camera must know about a play. Bodies come from the baked animation (forward kinematics
// of the drawn skeleton, whole body: top of the head to the toes, hands included), the ball and its holder from the same file, the
// events from the play and its intel file. Pure: works on Anim (src/gev2/anim.ts) and on parseLite() in node.
import type {Play} from '../../tactical/play.ts';
import {FIBA} from '../../tactical/geometry.ts';
import offRig from '../../t3d/realism-v3-2/rigs/e2a-off-v32.rig.json';
import defRig from '../../t3d/realism-v3-2/rigs/e2a-def-v32.rig.json';
import type {Intel, IntelEvent} from '../intel.ts';
import type {V3} from './math.ts';
import {add, clamp, cross, dist, segSeg} from './math.ts';

type Rle = [number, string | null][];
/** the part of Anim that cameras read */
export type AnimLite = {fps: number; n: number; duration: number; bones: string[]; players: Record<string, {team: 'O' | 'X'; rig: string; sc: number; q: Int16Array; hips: Float32Array}>;
  ball: {pos: Float32Array; holder: Rle; flight: Rle}};
type Rig = {bones: {name: string; parent: string | null; head: number[]; tail: number[]; R: number[]}[]; restJoints: Record<string, number[]>};
const RIGS: Record<string, Rig> = {'e2a-off-v32': offRig as unknown as Rig, 'e2a-def-v32': defRig as unknown as Rig};

/** e2a.anim/v1 JSON -> AnimLite (node and tests; the renderer uses parseAnim) */
export const parseLite = (d: any): AnimLite => {
  const by = (s: string) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; };
  return {fps: d.fps, n: d.n, duration: d.duration, bones: d.bones, ball: {pos: new Float32Array(by(d.ball.pos)), holder: d.ball.holder, flight: d.ball.flight},
    players: Object.fromEntries(Object.entries(d.players as Record<string, any>).map(([id, p]) => [id, {team: p.team, rig: p.rig, sc: p.sc, q: new Int16Array(by(p.q)), hips: new Float32Array(by(p.hips))}]))};
};

export type Capsule = [V3, V3, number];
export type Body = {top: V3; head: V3; neck: V3; chest: V3; hips: V3; sh: V3[]; el: V3[]; hand: V3[]; hip: V3[]; kn: V3[]; an: V3[]; heel: V3[]; toe: V3[]};
export type Part = 'body' | 'legs' | 'feet' | 'upper' | 'hands';
export const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
/** ring and board, for shots that must show the target */
export const HOOP: V3[] = [[0.23, 1.575, 3.05], [-0.23, 1.575, 3.05], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95], [0, 1.575, 2.7]];
export const BALL_R = 0.121;

const rot = (q: number[], v: V3): V3 => { const u: V3 = [q[0], q[1], q[2]], t = cross(u, v).map((x) => 2 * x) as V3; return add(add(v, t, q[3]), cross(u, t)); };
type Chain = {parent: number[]; order: number[]; local: V3[]; at: Record<string, number>; pts: Record<string, [number, V3]>};
const chains = new Map<string, Chain>();
const chainOf = (rig: string): Chain => {
  let c = chains.get(rig);
  if (c) return c;
  const R = RIGS[rig] ?? RIGS['e2a-off-v32'], at: Record<string, number> = Object.fromEntries(R.bones.map((b, i) => [b.name, i]));
  const parent = R.bones.map((b) => (b.parent ? at[b.parent] : -1));
  const inv = (i: number) => { const r = R.bones[i].R; return [-r[0], -r[1], -r[2], r[3]]; };
  const loc = (i: number, p: number[]): V3 => rot(inv(i), [p[0] - R.bones[i].head[0], p[1] - R.bones[i].head[1], p[2] - R.bones[i].head[2]]);
  const local = R.bones.map((b, i) => (parent[i] < 0 ? [0, 0, 0] as V3 : loc(parent[i], b.head)));
  const depth = (i: number): number => (parent[i] < 0 ? 0 : 1 + depth(parent[i]));
  const order = R.bones.map((_, i) => i).filter((i) => !/finger|thumb/.test(R.bones[i].name)).sort((a, b) => depth(a) - depth(b));
  const tip = (b: string): [number, V3] => [at[b], loc(at[b], R.bones[at[b]].tail)];
  const joint = (b: string, j: string): [number, V3] => [at[b], loc(at[b], R.restJoints[j] ?? R.bones[at[b]].tail)];
  c = {parent, order, local, at, pts: {top: tip('head'), handL: joint('hand.L', 'handL'), handR: joint('hand.R', 'handR'), heelL: joint('foot.L', 'heelL'), heelR: joint('foot.R', 'heelR'), toeL: tip('toe.L'), toeR: tip('toe.R')}};
  chains.set(rig, c);
  return c;
};
const rle = (r: Rle, f: number) => { let v: string | null = null; for (const [i, x] of r) { if (i > f) break; v = x; } return v; };

export type Flight = {type: 'pass' | 'shot' | 'layup'; from: string; to?: string; t0: number; t1: number};
export class Stage {
  readonly play: Play;
  readonly anim: AnimLite;
  readonly intel?: Intel;
  readonly ids: string[];
  readonly duration: number;
  readonly flights: Flight[];
  private cache = new Map<string, Body>();
  constructor(play: Play, anim: AnimLite, intel?: Intel) {
    this.play = play;
    this.anim = anim;
    this.intel = intel;
    this.ids = Object.keys(anim.players);
    this.duration = anim.duration;
    this.flights = ((play.ball ?? []) as any[]).filter((e) => e.type === 'pass' || e.type === 'shot' || e.type === 'layup')
      .map((e) => ({type: e.type, from: e.from ?? e.player, to: e.to, t0: e.t0, t1: e.t1}));
  }
  private frame(t: number) { return clamp(Math.round(t * this.anim.fps), 0, this.anim.n - 1); }
  team(id: string) { return this.anim.players[id].team; }
  /** joints of the drawn body at play time t (nearest baked frame) */
  body(id: string, t: number): Body {
    const f = this.frame(t), key = `${id}|${f}`, hit = this.cache.get(key);
    if (hit) return hit;
    const p = this.anim.players[id], c = chainOf(p.rig), B = this.anim.bones.length, P: V3[] = [], Q: number[][] = [];
    const idx = (n: string) => this.anim.bones.indexOf(n);
    const names = Object.keys(c.at);
    for (const i of c.order) {
      const o = (f * B + idx(names[i])) * 4, l = Math.hypot(p.q[o], p.q[o + 1], p.q[o + 2], p.q[o + 3]) || 1;
      Q[i] = [p.q[o] / l, p.q[o + 1] / l, p.q[o + 2] / l, p.q[o + 3] / l];
      const k = c.parent[i];
      P[i] = k < 0 ? [p.hips[f * 3], p.hips[f * 3 + 1], p.hips[f * 3 + 2]] : add(P[k], rot(Q[k], c.local[i]), p.sc);
    }
    const J = (n: string) => P[c.at[n]], T = (n: string) => { const [i, v] = c.pts[n]; return add(P[i], rot(Q[i], v), p.sc); };
    const b: Body = {top: T('top'), head: J('head'), neck: J('neck'), chest: J('chest'), hips: J('hips'), sh: [J('upperarm.L'), J('upperarm.R')], el: [J('forearm.L'), J('forearm.R')], hand: [T('handL'), T('handR')],
      hip: [J('thigh.L'), J('thigh.R')], kn: [J('shin.L'), J('shin.R')], an: [J('foot.L'), J('foot.R')], heel: [T('heelL'), T('heelR')], toe: [T('toeL'), T('toeR')]};
    this.cache.set(key, b);
    return b;
  }
  /** points that must be in the picture: the whole body or one part of it */
  points(id: string, t: number, part: Part = 'body'): V3[] {
    const b = this.body(id, t);
    if (part === 'feet') return [...b.heel, ...b.toe, ...b.an];
    if (part === 'legs') return [...b.heel, ...b.toe, ...b.kn, b.hips];
    if (part === 'hands') return [...b.hand, ...b.el, b.chest];
    if (part === 'upper') return [b.top, ...b.hand, ...b.el, ...b.sh, b.hips];
    return [b.top, b.head, ...b.hand, ...b.el, b.hips, ...b.kn, ...b.heel, ...b.toe];
  }
  capsules(id: string, t: number): Capsule[] {
    const b = this.body(id, t);
    return [[b.hips, b.neck, 0.17], [b.head, b.top, 0.11], [b.hip[0], b.kn[0], 0.09], [b.hip[1], b.kn[1], 0.09], [b.kn[0], b.an[0], 0.065], [b.kn[1], b.an[1], 0.065],
      [b.sh[0], b.el[0], 0.055], [b.sh[1], b.el[1], 0.055], [b.el[0], b.hand[0], 0.045], [b.el[1], b.hand[1], 0.045]];
  }
  ball(t: number): V3 {
    const x = clamp(t * this.anim.fps, 0, this.anim.n - 1), i = Math.min(this.anim.n - 2, Math.floor(x)), u = x - i, p = this.anim.ball.pos;
    return [0, 1, 2].map((k) => p[i * 3 + k] + (p[i * 3 + 3 + k] - p[i * 3 + k]) * u) as V3;
  }
  holder(t: number) { return rle(this.anim.ball.holder, this.frame(t)); }
  /** pass, shot or layup that is in the air at t (by the play, so the same times as the marks) */
  flight(t: number) { return this.flights.find((f) => t > f.t0 && t < f.t1); }
  events(type?: string): IntelEvent[] { const E = this.intel?.events ?? []; return type ? E.filter((e) => e.type === type) : E; }
  mark(m: string | number): number { if (typeof m === 'number') return m; const v = this.play.marks?.[m]; if (v === undefined) throw new Error(`gev2 camera: mark "${m}" not in play ${this.play.id}`); return v; }

  /** 0..1: how much of the body (head and trunk count more) is hidden behind OTHER bodies, seen from cam */
  hidden(id: string, t: number, cam: V3, only?: string[]): number {
    const b = this.body(id, t);
    const P: [V3, number][] = [[b.top, 1.5], [b.head, 2], [b.chest, 2], [b.hips, 1.5], [b.kn[0], 1], [b.kn[1], 1], [b.an[0], 0.7], [b.an[1], 0.7], [b.hand[0], 0.7], [b.hand[1], 0.7]];
    let s = 0, w = 0;
    for (const [p, k] of P) { w += k; if (this.blocked(p, t, cam, id, only)) s += k; }
    return s / w;
  }
  ballHidden(t: number, cam: V3) { return this.blocked(this.ball(t), t, cam, undefined, undefined, 0.02); }
  private blocked(p: V3, t: number, cam: V3, self?: string, only?: string[], slack = 0.06) {
    const D = dist(cam, p);
    for (const o of only ?? this.ids) {
      if (o === self) continue;
      for (const [a, b, r] of this.capsules(o, t)) { const [d, u] = segSeg(cam, p, a, b); if (d < r && u * D < D - slack - r) return true; }
    }
    return false;
  }
}
const stages = new WeakMap<object, Stage>();
/** one Stage per animation object (joints are cached) */
export const stageOf = (play: Play, anim: AnimLite, intel?: Intel): Stage => {
  const s = stages.get(anim);
  if (s && s.play === play && (!intel || s.intel === intel)) return s;
  const n = new Stage(play, anim, intel ?? (s?.play === play ? s.intel : undefined));
  stages.set(anim, n);
  return n;
};
