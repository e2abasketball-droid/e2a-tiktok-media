// E2A Graphics Engine V2: what every hand does, as weights of the hand morphs of the athletes (CONTRACTS.md 1b: grip, open, flick, fist per
// side, 0 = relaxed). The baked file says it (`players[id].hands`); older files say nothing, then it is derived here from the ball, the
// arms and the tags. The whole track is computed once per file and only sampled per frame: a pure function of the play second.
import type {Anim, RigDesc} from './anim';
import {RIGS} from './anim';

export const HAND_SHAPES = ['grip', 'open', 'flick', 'fist'] as const;
type Track = Record<string, Float32Array>;
type V = [number, number, number];
/** ball radius + palm thickness: palm point of the rig -> centre of a held ball (tools/gev2/ball/common.py HOLD) */
export const HOLD = 0.133;

const rot = (q: ArrayLike<number>, o: number, v: ArrayLike<number>): V => {
  const x = q[o], y = q[o + 1], z = q[o + 2], w = q[o + 3];
  const tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]);
  return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx];
};
const conj = (q: ArrayLike<number>) => { const n = Math.hypot(q[0], q[1], q[2], q[3]) || 1; return [-q[0] / n, -q[1] / n, -q[2] / n, q[3] / n]; };
const sub = (a: ArrayLike<number>, b: ArrayLike<number>): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const step = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

type Fingers = Record<'L' | 'R', {palm: number[]; palmN: number[]}>;
/** bones from the pelvis to the hand; at(i) = head of bone i + 1 in the frame of bone i */
export const armChain = (s: string) => ['hips', 'spine', 'chest', `clavicle.${s}`, `upperarm.${s}`, `forearm.${s}`, `hand.${s}`];
/** offsets along that chain in the frame of the parent bone (rig metres, play axes); the last one = centre of the ball in that hand */
export const armOffsets = (rig: RigDesc, s: 'L' | 'R', sc: number): V[] => {
  const by = new Map(rig.bones.map((b) => [b.name, b] as const)), c = armChain(s), f = (rig as RigDesc & {fingers?: Fingers}).fingers?.[s];
  return c.map((n, i) => {
    const b = by.get(n)!;
    const p = i < 6 ? by.get(c[i + 1])!.head : f ? f.palm.map((x, k) => x + (f.palmN[k] * HOLD) / sc) : b.tail;
    return rot(conj(b.R), 0, sub(p, b.head));
  });
};

const gauss = (x: Float32Array, sig: number) => {
  const r = Math.ceil(sig * 3), w: number[] = [];
  let S = 0;
  for (let k = -r; k <= r; k++) { const g = Math.exp(-(k * k) / (2 * sig * sig)); w.push(g); S += g; }
  const y = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) {
    let v = 0;
    for (let k = -r; k <= r; k++) v += w[k + r] * x[Math.max(0, Math.min(x.length - 1, i + k))];
    y[i] = v / S;
  }
  return y;
};
const expand = <T,>(r: [number, T][] | undefined, n: number): (T | null)[] => {
  const o: (T | null)[] = new Array(n).fill(null);
  (r ?? []).forEach(([i, v], k) => { for (let f = i; f < (r![k + 1]?.[0] ?? n) && f < n; f++) o[f] = v; });
  return o;
};

const derive = (a: Anim, id: string): Track => {
  const p = a.players[id], n = a.n, B = a.bones.length, rig = RIGS[p.rig] ?? RIGS['e2a-off-v32'];
  const holder = expand(a.ball.holder, n), state = expand(a.ball.state, n), tag = expand(p.tags, n);
  const raw: Track = {}, F = a.fps;
  // releases of this player: [frame, shot?]
  const rel: [number, boolean][] = [];
  for (let f = 1; f < n; f++) if (holder[f - 1] === id && holder[f] !== id) { const s = state.slice(f, Math.min(n, f + 8)).join(' '); rel.push([f, state.length && a.ball.state ? s.includes('shot') : f > n * 0.6]); }
  const wristZ: Record<string, Float32Array> = {L: new Float32Array(n), R: new Float32Array(n)};
  for (const s of ['L', 'R'] as const) {
    const chain = armChain(s).map((b) => a.bones.indexOf(b)), off = armOffsets(rig, s, p.sc);
    const g = new Float32Array(n), o = new Float32Array(n), k = new Float32Array(n), fi = new Float32Array(n);
    for (let f = 0; f < n; f++) {
      let P: V = [p.hips[f * 3], p.hips[f * 3 + 1], p.hips[f * 3 + 2]], sh = P, wr = P;
      for (let i = 0; i < 7; i++) {
        const q = (f * B + chain[i]) * 4, m = Math.hypot(p.q[q], p.q[q + 1], p.q[q + 2], p.q[q + 3]) || 1;
        const v = rot([p.q[q] / m, p.q[q + 1] / m, p.q[q + 2] / m, p.q[q + 3] / m], 0, off[i]);
        P = [P[0] + v[0] * p.sc, P[1] + v[1] * p.sc, P[2] + v[2] * p.sc];
        if (i === 3) sh = P;
        if (i === 5) wr = P;
      }
      wristZ[s][f] = wr[2];
      const d = Math.hypot(P[0] - a.ball.pos[f * 3], P[1] - a.ball.pos[f * 3 + 1], P[2] - a.ball.pos[f * 3 + 2]);
      g[f] = 1 - step(0.035, 0.16, d);
      const up = step(-0.22, 0.08, wr[2] - sh[2]), wide = step(0.30, 0.47, Math.hypot(wr[0] - sh[0], wr[1] - sh[1]));
      const mine = holder[f] === id, next = !mine && holder[Math.min(n - 1, f + Math.round(0.35 * F))] === id;
      o[f] = p.team === 'X' && !mine ? Math.max(up, wide) : next ? 0.8 : mine && String(state[f]).startsWith('dribble') && d < 1.1 ? 0.45 : 0.75 * up;
      const T = String(tag[f] ?? '');
      fi[f] = /screen/.test(T) ? 0.75 : /run|sprint/.test(T) ? 0.4 : 0;
    }
    raw[`grip.${s}`] = g; raw[`open.${s}`] = o; raw[`flick.${s}`] = k; raw[`fist.${s}`] = fi;
  }
  for (const [f0, shot] of rel) {
    const m = Math.min(n - 1, f0 + 4), hi = wristZ.L[m] > wristZ.R[m] + 0.03 ? 'L' : 'R';
    for (let f = f0; f < Math.min(n, f0 + Math.round(0.75 * F)); f++) {
      const u = (f - f0) / F;
      if (shot) { if (wristZ[hi][f] > wristZ[hi][m] - 0.35) raw[`flick.${hi}`][f] = 1 - step(0.5, 0.75, u); } else for (const s of 'LR') raw[`open.${s}`][f] = Math.max(raw[`open.${s}`][f], 0.8 * (1 - step(0.25, 0.45, u)));
    }
  }
  for (const s of 'LR') for (let f = 0; f < n; f++) {        // one shape rules: the ball, then the follow-through, then the open hand
    const g = raw[`grip.${s}`][f], k = raw[`flick.${s}`][f] * (1 - g), o = raw[`open.${s}`][f] * (1 - g) * (1 - k);
    raw[`flick.${s}`][f] = k; raw[`open.${s}`][f] = o; raw[`fist.${s}`][f] *= (1 - g) * (1 - k) * (1 - o);
  }
  return Object.fromEntries(Object.entries(raw).map(([m, x]) => [m, gauss(x, (m.startsWith('grip') ? 0.022 : 0.05) * F)]));
};

const cache = new WeakMap<Anim, Record<string, Track>>();
/** weights 0..1 per frame of every hand shape of a player */
export const handTrack = (a: Anim, id: string): Track => {
  let c = cache.get(a);
  if (!c) cache.set(a, (c = {}));
  if (!c[id]) {
    const h = a.players[id].hands;
    c[id] = h ? Object.fromEntries(Object.entries(h).map(([m, u]) => [m, Float32Array.from(u, (x) => x / 255)])) : derive(a, id);
  }
  return c[id];
};
/** weights at a play second */
export const handsAt = (a: Anim, id: string, t: number): Record<string, number> => {
  const f = Math.max(0, Math.min(a.n - 1, t * a.fps)), i = Math.max(0, Math.min(a.n - 2, Math.floor(f))), u = a.n < 2 ? 0 : f - i;
  return Object.fromEntries(Object.entries(handTrack(a, id)).map(([m, x]) => [m, x[i] + (x[Math.min(i + 1, a.n - 1)] - x[i]) * u]));
};
