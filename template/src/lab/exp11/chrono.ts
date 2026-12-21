// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" EXPERIMENT 2: CHRONOPHOTOGRAPHY / TIME-SLICE (pure, no React).
//
// A whole action in ONE frame (Marey / Muybridge stroboscope): translucent "ghosts" of the ball and of the key players at
// instants spaced EVENLY IN SPACE (arc length), not in time, so a fast cut and a slow lift both read as clean beads and the
// ghosts never pile up where a player stands still. Older ghosts are fainter (time reads as opacity).
// Everything comes from the canonical sampler (sample(play, t)): ghosts are exact past positions, nothing is invented.
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';

export type V3 = [number, number, number];
export const CH = {
  dt: 1 / 60,        // s fine sampling step for the arc length
  minGap: 0.55,      // m minimum spacing of two player ghosts (body width ~0.5 m: no overlap blob)
  ballGap: 0.9,      // m minimum spacing of two ball beads
  maxGhosts: 7,      // per player
  maxBeads: 14,      // ball
  minTravel: 1.5,    // m a player must travel in the window to be a "key player"
  aOld: 0.22, aNew: 0.62, // ghost opacity: oldest -> newest
  sepAny: 0.77,      // m wave 3: minimum distance of a ghost to ANY other ghost of the same player and to the live body
  maxGhostsV33: 5,   // wave 3 (chrono33): v33 skinned ghosts per player (cost: one skinned instance + depth pre-pass each)
  aOld33: 0.3, aNew33: 0.72, // v33 ghost opacity: lit kit materials read at higher alpha without hiding the floor
};

/** positions of a path f(t) on [t0, t1] at CH.dt (inclusive ends) */
export const pathOf = (f: (t: number) => V3, t0: number, t1: number, dt = CH.dt): {t: number; p: V3}[] => {
  const n = Math.max(1, Math.ceil((t1 - t0) / dt));
  return Array.from({length: n + 1}, (_, i) => { const t = Math.min(t1, t0 + i * dt); return {t, p: f(t)}; });
};
/** cumulative arc length (m) of a sampled path; `planar` ignores z (players) */
export const arcLength = (pts: {p: V3}[], planar = false): number[] => {
  const out = [0];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1].p, b = pts[i].p;
    out.push(out[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], planar ? 0 : b[2] - a[2]));
  }
  return out;
};

/** strobe instants evenly spaced in arc length: n = clamp(floor(L / gap) + 1, 2, max). Always includes t0 and t1.
 *  A path shorter than `gap` returns [t1] only (one ghost = the live body, nothing to strobe). Deterministic. */
export const strobeTimes = (f: (t: number) => V3, t0: number, t1: number, gap: number, max: number, planar = false): number[] => {
  const pts = pathOf(f, t0, t1);
  const s = arcLength(pts, planar), L = s[s.length - 1];
  if (L < gap) return [t1];
  const n = Math.max(2, Math.min(max, Math.floor(L / gap) + 1));
  const out: number[] = [];
  let j = 0;
  for (let k = 0; k < n; k++) {
    const target = (L * k) / (n - 1);
    while (j < s.length - 2 && s[j + 1] < target) j++;
    const u = s[j + 1] > s[j] ? (target - s[j]) / (s[j + 1] - s[j]) : 0;
    out.push(Math.round((pts[j].t + (pts[j + 1].t - pts[j].t) * Math.max(0, Math.min(1, u))) * 1000) / 1000);
  }
  return out;
};

/** planar distance travelled by a player in [t0, t1] */
export const travel = (play: Play, id: string, t0: number, t1: number): number => {
  const pts = pathOf((t) => { const p = sample(play, t).players[id].pos; return [p[0], p[1], 0]; }, t0, t1, 1 / 30);
  const s = arcLength(pts, true);
  return s[s.length - 1];
};
/** key players of an action: the ball handlers in the window first, then the longest movers, >= CH.minTravel m */
export const keyPlayers = (play: Play, t0: number, t1: number, max = 3): string[] => {
  const touched = new Set<string>();
  for (const e of play.ball) {
    const a = 't0' in e ? e.t0 : e.from, b = 't1' in e ? e.t1 : e.to;
    if (b < t0 || a > t1) continue;
    if ('player' in e) touched.add(e.player);
    if (e.type === 'pass') { touched.add(e.from); touched.add(e.to); }
  }
  const moves = play.players.map((p) => ({id: p.id, d: travel(play, p.id, t0, t1), ball: touched.has(p.id)}))
    .filter((m) => m.d >= CH.minTravel);
  moves.sort((a, b) => Number(b.ball) - Number(a.ball) || b.d - a.d || a.id.localeCompare(b.id));
  return moves.slice(0, max).map((m) => m.id);
};

export type Ghost = {id: string; t: number; alpha: number; order: number};
export type ChronoPlan = {t0: number; t1: number; players: string[]; ghosts: Ghost[]; beads: {t: number; p: V3; alpha: number}[];
  /** the full ball path (for the thin trajectory line) */ ballPath: V3[]};

const ramp = (k: number, n: number) => (n <= 1 ? CH.aNew : CH.aOld + ((CH.aNew - CH.aOld) * k) / (n - 1));

/** the whole time-slice of [t0, t1]. `upTo` (build-up animation, default t1): only ghosts/beads at or before upTo are
 *  returned, so the stroboscope "draws itself" as the action plays. The live body (t == upTo) is never ghosted. */
/** `maxGhosts` (default CH.maxGhosts): fewer ghosts per player (the v33 ghosts are full skinned meshes: CH.maxGhostsV33) */
export const chronoPlan = (play: Play, t0: number, t1: number, opts: {players?: string[]; upTo?: number; maxGhosts?: number} = {}): ChronoPlan => {
  const ids = opts.players ?? keyPlayers(play, t0, t1);
  const upTo = opts.upTo ?? t1;
  const ghosts: Ghost[] = [];
  for (const id of ids) {
    const ts = strobeTimes((t) => { const p = sample(play, t).players[id].pos; return [p[0], p[1], 0]; }, t0, t1, CH.minGap * 2.2, opts.maxGhosts ?? CH.maxGhosts, true);
    // wave 3: a path that comes BACK (closeout and recover, cut and replace) puts two ghosts on the same spot even when
    // evenly spaced in arc length: keep a ghost only if it is >= CH.sepAny from every kept ghost and from the live body
    const live = sample(play, Math.min(upTo, t1)).players[id].pos;
    const kept: number[][] = [];
    ts.forEach((t, k) => {
      if (t >= upTo - 0.12) return;
      const q = sample(play, t).players[id].pos;
      if (Math.hypot(q[0] - live[0], q[1] - live[1]) < CH.sepAny || kept.some((o) => Math.hypot(q[0] - o[0], q[1] - o[1]) < CH.sepAny)) return;
      kept.push(q); ghosts.push({id, t, alpha: ramp(k, ts.length), order: k});
    });
  }
  const bt = strobeTimes((t) => sample(play, t).ball.pos as V3, t0, t1, CH.ballGap, CH.maxBeads);
  const beads = bt.map((t, k) => ({t, p: sample(play, t).ball.pos as V3, alpha: ramp(k, bt.length)})).filter((b) => b.t < upTo - 0.05);
  const ballPath = pathOf((t) => sample(play, t).ball.pos as V3, t0, Math.min(t1, upTo), 1 / 30).map((q) => q.p);
  return {t0, t1, players: ids, ghosts, beads, ballPath};
};

/** minimum planar distance between two ghosts of the same player (QA: must be >= CH.minGap) */
export const minGhostGap = (play: Play, plan: ChronoPlan): number => {
  let m = Infinity;
  for (const id of plan.players) {
    const g = plan.ghosts.filter((x) => x.id === id).map((x) => sample(play, x.t).players[id].pos);
    for (let i = 1; i < g.length; i++) m = Math.min(m, Math.hypot(g[i][0] - g[i - 1][0], g[i][1] - g[i - 1][1]));
  }
  return m;
};

/** v33 ghost opacity: the same oldest->newest ramp re-mapped to [CH.aOld33, CH.aNew33] */
export const alpha33 = (a: number) => {
  const u = CH.aNew > CH.aOld ? Math.max(0, Math.min(1, (a - CH.aOld) / (CH.aNew - CH.aOld))) : 1;
  return Math.round((CH.aOld33 + (CH.aNew33 - CH.aOld33) * u) * 1000) / 1000;
};
