// E2A Innovation Lab — Motion Constraints V5 (2026-12-20, Project 01 Next-Generation Animation Engine). OPT-IN.
//
// A track post-pass that keeps every authored PATH and every ball-event moment, and changes only WHEN a player is where
// along his path, so that the body centre obeys human limits. Output = a NEW play (new id, dense waypoints, flag
// `motionV5`); the engine's sampler (play.ts posAt / clamped spline) then draws it unchanged. Nothing here runs unless a
// caller applies it, and no approved play file is ever rewritten.
//
// What it enforces per run (a run = stretch between two standing points, as play.ts splits tracks):
//   * acceleration profile of a sprint start: a_acc(v) = A_PEAK·max(0.35, 1 − v/V_TOP) (7 m/s² from rest, ~4 at 4 m/s)
//   * braking limit A_DEC (7 m/s²), ending at rest with a ramp (no instant stop)
//   * turn-radius cap at speed: v ≤ sqrt(A_LAT / κ) (a cut slows down to a radius a human can hold, v²/r ≤ A_LAT)
//   * minimum run duration: a run that cannot be done within the limits starts EARLIER, into the standing time before it
//     (never before one of the player's own ball events), or ends a little later when nothing is anchored at its end
//   * anchors: the player's own ball events inside a run (catch, pass, hold, shot, rebound) keep their exact position and
//     their original speed; only the stretches between anchors are re-timed
//   * screen arrival: a screener reaches his spot >= SCREEN_SET s before his 'screen' action starts (decelerates and sets,
//     no sliding into the screen) when the standing time before the run allows it
//   * closeout: sprint, then chop steps (speed capped at CHOP_V over the last CHOP_D m), 'closeout' action (high hand,
//     short steps) added for the approach when the play has none there
//   * catch with momentum: a receiver who arrives running at a catch keeps CATCH_V m/s through the catch spot (exact spot,
//     exact time) and brakes over <= CATCH_OVER m after it; the next run blends that offset away (deviation reported)
// Body yaw: `motionV5` in the play also switches the legacy rig heading (rig.ts simulate) to an anticipated target and a
// 10 rad/s cap; V3.3 bodies get the existing opt-in Natural Pivot flags (turnSteps, turnStepsAccel).
import {posAt, type Play, type Waypoint, type BallEvent} from '../../tactical/play.ts';

export const MV5 = {
  A_PEAK: 7.0, V_TOP: 9.0, A_MIN_FRAC: 0.35, A_DEC: 7.0, A_LAT: 7.5, V_CAP: 8.5,
  SCREEN_SET: 0.15, CHOP_V: 1.6, CHOP_D: 0.9, CATCH_V: 2.0, CATCH_OVER: 0.35, CATCH_DEC: 5.5,
  HZ: 30, MIN_IDLE: 0.08, EV_TOL: 0.3, MERGE_IDLE: 0.25, SEP_MIN: 0.9, EVENT_GAP: 0.12, KEEP_BELOW: 8.0, YAW_CAP: 10,
};
type Opts = Partial<typeof MV5> & {revert?: Record<string, number[]>; yaw?: boolean};
type V2 = [number, number];

export type RunLog = {player: string; t0: number; t1: number; nt0: number; nt1: number; len: number; rules: string[];
  peakBefore: number; peakPred: number; accScale: number};
export type MotionV5Report = {version: string; runs: RunLog[]; kept: number; changed: number; maxEventDev: number;
  eventDev: {t: number; player: string; dev: number}[]; addedActions: string[]};

const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

/** run intervals exactly as play.ts runs() splits a track */
export const runIntervals = (wp: Waypoint[]): {i0: number; i1: number}[] => {
  const out: {i0: number; i1: number}[] = [];
  const same = (p: Waypoint, q: Waypoint) => Math.abs(p[1] - q[1]) < 1e-6 && Math.abs(p[2] - q[2]) < 1e-6;
  let s = 0;
  for (let i = 1; i <= wp.length; i++) {
    if (i === wp.length || same(wp[i], wp[i - 1])) {
      if (i - 1 > s) out.push({i0: s, i1: i - 1});
      s = i;
    }
  }
  return out;
};

/** every ball-event time that concerns `id` (catch, release, hold edges, shot, rebound) */
export const eventTimes = (play: Play, id: string): number[] => {
  const ts: number[] = [];
  for (const e of play.ball as BallEvent[]) {
    if (e.type === 'pass') { if (e.from === id) ts.push(e.t0); if (e.to === id) ts.push(e.t1); }
    else if (e.type === 'hold') { if (e.player === id) ts.push(e.from, e.to); }
    else if ((e as {player?: string}).player === id) ts.push((e as {t0: number}).t0, (e as {t1: number}).t1);
  }
  return [...new Set(ts.map((t) => +t.toFixed(4)))].sort((a, b) => a - b);
};

/** peak horizontal acceleration (0.1 s central difference of 240 Hz velocity), like qc2's series */
export const peakAcc = (f: (t: number) => V2, t0: number, t1: number, hz = 240): number => {
  const n = Math.max(2, Math.round((t1 - t0) * hz));
  const p: V2[] = [];
  for (let i = -36; i <= n + 36; i++) p.push(f(clamp(t0 + i / hz, t0, t1)));
  const v = p.map((q, i) => (i === 0 || i === p.length - 1 ? [0, 0] : [(p[i + 1][0] - p[i - 1][0]) * hz / 2, (p[i + 1][1] - p[i - 1][1]) * hz / 2]));
  const w = Math.round(0.05 * hz);
  let m = 0;
  for (let i = w + 1; i < v.length - w - 1; i++) m = Math.max(m, Math.hypot(v[i + w][0] - v[i - w][0], v[i + w][1] - v[i - w][1]) / (2 * w / hz));
  return m;
};

type Path = {s: number[]; p: V2[]; kap: number[]; L: number};
/** arc-length table of the original drawn path between t0 and t1 (uniform ds), curvature smoothed over ~0.3 m */
const pathOf = (f: (t: number) => V2, t0: number, t1: number): {path: Path; sAt: (t: number) => number; vAt: (t: number) => number} => {
  const hz = 480;
  const n = Math.max(2, Math.round((t1 - t0) * hz));
  const ts: number[] = [], ss: number[] = [], ps: V2[] = [];
  let acc = 0;
  for (let i = 0; i <= n; i++) {
    const t = t0 + (t1 - t0) * i / n;
    const q = f(t);
    if (i) acc += Math.hypot(q[0] - ps[i - 1][0], q[1] - ps[i - 1][1]);
    ts.push(t); ss.push(acc); ps.push(q);
  }
  const L = acc;
  const sAt = (t: number) => { const u = clamp((t - t0) / (t1 - t0), 0, 1) * n; const i = Math.min(n - 1, Math.floor(u)); return ss[i] + (ss[i + 1] - ss[i]) * (u - i); };
  const vAt = (t: number) => (sAt(t + 1 / 120) - sAt(t - 1 / 120)) * 60;
  const ds = clamp(L / 400, 0.004, 0.02);
  const m = Math.max(2, Math.ceil(L / ds));
  const s: number[] = [], p: V2[] = [];
  let j = 0;
  for (let k = 0; k <= m; k++) {
    const sk = L * k / m;
    while (j < n - 1 && ss[j + 1] < sk) j++;
    const u = ss[j + 1] > ss[j] ? (sk - ss[j]) / (ss[j + 1] - ss[j]) : 0;
    s.push(sk); p.push([ps[j][0] + (ps[j + 1][0] - ps[j][0]) * u, ps[j][1] + (ps[j + 1][1] - ps[j][1]) * u]);
  }
  // heading per segment -> curvature, over a 0.15 m baseline each side (robust to tiny wiggles at low speed)
  const hb = Math.max(1, Math.round(0.15 / (L / m)));
  const kap = s.map((_, k) => {
    const a = Math.max(0, k - hb), b = Math.min(m, k + hb);
    if (k - a < 1 || b - k < 1) return 0;
    const h1 = Math.atan2(p[k][1] - p[a][1], p[k][0] - p[a][0]);
    const h2 = Math.atan2(p[b][1] - p[k][1], p[b][0] - p[k][0]);
    return Math.abs(wrap(h2 - h1)) / Math.max(1e-6, (s[b] - s[a]) / 2);
  });
  return {path: {s, p, kap, L}, sAt, vAt};
};

const pAtS = (P: Path, s: number): V2 => {
  const m = P.s.length - 1;
  const u = clamp(s / Math.max(1e-9, P.L), 0, 1) * m;
  const i = Math.min(m - 1, Math.floor(u));
  const w = u - i;
  return [P.p[i][0] + (P.p[i + 1][0] - P.p[i][0]) * w, P.p[i][1] + (P.p[i + 1][1] - P.p[i][1]) * w];
};

/** time-optimal-with-cap speed profile on [sa, sb] of a path, boundary speeds v0/v1, total time T.
 *  Returns s(t) sampled at 240 Hz (relative time) and the acceleration scale that was needed (1 = within limits). */
export const solveSegment = (kap: (s: number) => number, sa: number, sb: number, T: number, v0: number, v1: number, o: typeof MV5,
  chop?: {from: number; v: number}): {s: number[]; scale: number} => {
  const L = sb - sa;
  const hz = 240;
  const N = Math.max(1, Math.round(T * hz));
  if (L < 1e-4) return {s: new Array(N + 1).fill(sa), scale: 1};
  const n = clamp(Math.ceil(L / 0.005), 20, 4000);
  const ds = L / n;
  const prof = (cap: number, k: number) => {
    const aAcc = (v: number) => k * o.A_PEAK * Math.max(o.A_MIN_FRAC, 1 - v / o.V_TOP);
    const aDec = k * o.A_DEC;
    const vc: number[] = [];
    for (let i = 0; i <= n; i++) {
      const s = sa + i * ds;
      let c = Math.min(cap, Math.sqrt(k * o.A_LAT / Math.max(1e-6, kap(s))));
      if (chop && s >= chop.from) c = Math.min(c, chop.v);
      // let the boundary speeds in: a cap below v0 / v1 is reached with a braking / accelerating ramp, not a step
      c = Math.max(c, Math.sqrt(Math.max(0, v0 * v0 - 2 * aDec * (i * ds))), Math.sqrt(Math.max(0, v1 * v1 - 2 * aAcc(v1) * (L - i * ds))));
      vc.push(c);
    }
    const v = new Array(n + 1).fill(0);
    v[0] = v0;
    for (let i = 1; i <= n; i++) v[i] = Math.min(vc[i], Math.sqrt(v[i - 1] * v[i - 1] + 2 * aAcc(v[i - 1]) * ds));
    v[n] = Math.min(v[n], v1);
    for (let i = n - 1; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] * v[i + 1] + 2 * aDec * ds));
    let t = 0;
    const tt = [0];
    for (let i = 0; i < n; i++) { t += 2 * ds / Math.max(1e-3, v[i] + v[i + 1]); tt.push(t); }
    return {v, tt, time: t};
  };
  let scale = 1;
  let cap = o.V_CAP;
  let best = prof(cap, 1);
  if (best.time > T) {
    // infeasible within the limits: raise all limits together just enough (reported as accScale)
    let lo = 1, hi = 6;
    for (let it = 0; it < 40; it++) { const mid = (lo + hi) / 2; if (prof(o.V_CAP * Math.min(1.25, mid), mid).time > T) lo = mid; else hi = mid; }
    scale = hi;
    best = prof(o.V_CAP * Math.min(1.25, hi), hi);
  } else {
    let lo = 0.02, hi = cap;
    for (let it = 0; it < 50; it++) { const mid = (lo + hi) / 2; if (prof(mid, 1).time > T) lo = mid; else hi = mid; }
    cap = hi;
    best = prof(cap, 1);
  }
  // s(t) on the 240 Hz grid, time-stretched so the segment lasts exactly T
  const k = T / best.time;
  const out: number[] = [];
  let j = 0;
  for (let q = 0; q <= N; q++) {
    const t = (q / hz) / k;
    while (j < n - 1 && best.tt[j + 1] < t) j++;
    const u = best.tt[j + 1] > best.tt[j] ? clamp((t - best.tt[j]) / (best.tt[j + 1] - best.tt[j]), 0, 1) : 0;
    out.push(sa + (j + u) * ds);
  }
  out[N] = sb;
  // jerk smoothing: Hann-smoothed speed over 0.1 s (boundary speeds held), re-integrated and re-scaled to the length
  const vel = out.map((x, q) => (q === 0 ? v0 : q === N ? v1 : (out[q + 1] - out[q - 1]) * hz / 2));
  const W = 12;
  const wts = Array.from({length: 2 * W + 1}, (_, i) => 0.5 - 0.5 * Math.cos(2 * Math.PI * (i + 1) / (2 * W + 2)));
  const ws = wts.reduce((a, b) => a + b, 0);
  const vs = vel.map((_, q) => { let a = 0; for (let i = -W; i <= W; i++) { const r = q + i; a += wts[i + W] * (r < 0 ? v0 : r > N ? v1 : vel[r]); } return a / ws; });
  const sm = [0];
  for (let q = 1; q <= N; q++) sm.push(sm[q - 1] + (vs[q] + vs[q - 1]) / (2 * hz));
  const f = sm[N] > 1e-9 ? L / sm[N] : 1;
  return {s: sm.map((x) => sa + x * f), scale};
};

type Piece = {t0: number; t1: number; at: (t: number) => V2; orig: boolean; wp?: Waypoint[]};

export const applyMotionV5 = (play: Play, opts: Opts = {}): {play: Play & {motionV5: unknown}; report: MotionV5Report} => {
  const o = {...MV5, ...opts};
  const out = JSON.parse(JSON.stringify(play)) as Play & {motionV5: unknown; actions?: Record<string, {type: string; from: number; to: number; face?: string}[]>};
  const acts = (out.actions ??= {});
  const report: MotionV5Report = {version: 'motionV5-0.1', runs: [], kept: 0, changed: 0, maxEventDev: 0, eventDev: [], addedActions: []};
  const team = Object.fromEntries(play.players.map((p) => [p.id, p.team]));
  const allTimes = [...new Set((play.ball as BallEvent[]).flatMap((e) => ['t0', 't1', 'from', 'to'].map((k) => (e as Record<string, unknown>)[k]).filter((x): x is number => typeof x === 'number')))].sort((a, b) => a - b);
  type PR = {runs: RunLog[]; kept: number; changed: number; added: {type: string; from: number; to: number}[]; addedLog: string[];
    track?: Waypoint[]; spans: {t0: number; t1: number; key: number}[]};
  const doPlayer = (spec: Play['players'][number], revert: Map<number, number>): PR => {
    const R: PR = {runs: [], kept: 0, changed: 0, added: [], addedLog: [], spans: []};
    const id = spec.id;
    const wp = play.tracks[id];
    if (!wp || wp.length < 2) return R;
    const orig = (t: number) => posAt(wp, t);
    const evs = eventTimes(play, id);
    const ri = runIntervals(wp);
    // planned new timing per run
    type Plan = {i0: number; i1: number; t0: number; t1: number; nt0: number; nt1: number; rules: string[]; keep: boolean;
      catchAt?: number; chop?: boolean; screenBy?: number};
    const plans: Plan[] = ri.map(({i0, i1}) => ({i0, i1, t0: wp[i0][0], t1: wp[i1][0], nt0: wp[i0][0], nt1: wp[i1][0], rules: [], keep: true}));
    // a stop shorter than MERGE_IDLE with none of his ball events in it is one run (run -> stop -> run in 0.2 s is not
    // a human stop; the path still passes the stop spot, the curvature cap slows him there)
    for (let r = plans.length - 1; r > 0; r--) {
      const A = plans[r - 1], B = plans[r];
      const dA = orig(A.t1), dA0 = orig(Math.max(A.t0, A.t1 - 0.25)), dB = orig(Math.min(B.t1, B.t0 + 0.25));
      const turn = Math.abs(wrap(Math.atan2(dB[1] - dA[1], dB[0] - dA[0]) - Math.atan2(dA[1] - dA0[1], dA[0] - dA0[0])));
      if (B.t0 - A.t1 < o.MERGE_IDLE && turn < 1.0 && !evs.some((t) => t >= A.t1 - 0.04 && t <= B.t0 + 0.04) && !(A.i0 === 0 && wp[0][3] === 'fly')) {
        plans.splice(r - 1, 2, {...A, i1: B.i1, t1: B.t1, nt1: B.t1, rules: ['merged-stop']});
      }
    }
    for (let r = 0; r < plans.length; r++) {
      const P = plans[r];
      if (P.i0 === 0 && wp[0][3] === 'fly') continue; // free-start entry run (already moving at t=0): untouched
      const {path} = pathOf(orig, P.t0, P.t1);
      if (path.L < 0.3) continue;
      const peak = peakAcc(orig, P.t0, P.t1);
      // closeout: defender run ending on (or with an explicit closeout action near) an attacker who has the ball
      const holderNear = play.ball.some((e) => e.type === 'hold' || e.type === 'pass' ? (() => {
        const who = e.type === 'hold' ? e.player : e.to;
        const tt = e.type === 'hold' ? e.from : e.t1;
        if (team[who] !== 'O' || Math.abs(tt - P.t1) > 0.8) return false;
        const a = posAt(play.tracks[who], P.t1), b = posAt(wp, P.t1);
        return Math.hypot(a[0] - b[0], a[1] - b[1]) < 2.4;
      })() : false);
      const coAct = (play as {actions?: Record<string, {type: string; from: number; to: number}[]>}).actions?.[id]?.some((a) => a.type === 'closeout' && a.from < P.t1 + 0.3 && a.to > P.t1 - 0.5);
      if (spec.team === 'X' && path.L > 1.5 && (holderNear || coAct)) { P.chop = true; P.rules.push('closeout'); }
      // catch with momentum: a pass to him lands at the end of a real run, and he does not hand off right after
      const inc = play.ball.find((e) => e.type === 'pass' && e.to === id && Math.abs(e.t1 - P.t1) < 0.08) as Extract<BallEvent, {type: 'pass'}> | undefined;
      if (inc && path.L > 1.5) {
        const next = play.ball.find((e) => (e.type === 'pass' && e.from === id && e.t0 > inc.t1) || ((e as {player?: string}).player === id && e.type !== 'hold' && (e as {t0: number}).t0 > inc.t1)) as {type: string; t0: number; style?: string} | undefined;
        const nextRun = plans[r + 1];
        if (!(next && (next.style === 'handoff' || next.t0 - inc.t1 < 0.5)) && !(nextRun && nextRun.t0 - P.t1 < 0.5)) { P.catchAt = inc.t1; P.rules.push('catch-momentum'); }
      }
      // screen arrival
      const scr = (play as {actions?: Record<string, {type: string; from: number; to: number}[]>}).actions?.[id]?.find((a) => a.type === 'screen' && P.t1 > a.from - o.SCREEN_SET && P.t1 < a.to);
      if (scr) { P.screenBy = scr.from - o.SCREEN_SET; P.rules.push('screen-set'); }
      if (peak > o.KEEP_BELOW) P.rules.push('accel');
      if (P.rules.length) P.keep = false;
      if ((revert.get(P.t0) ?? 0) >= 2) { P.keep = true; P.chop = false; }
      if (P.rules.length === 1 && P.rules[0] === 'merged-stop' && peak <= o.KEEP_BELOW) P.keep = true;
    }
    // timing: extend into the standing time around each run when the limits need it (or a screen needs an earlier set)
    for (let r = 0; r < plans.length; r++) {
      const P = plans[r];
      if (P.keep) continue;
      const prevEnd = r > 0 ? Math.max(plans[r - 1].t1, plans[r - 1].nt1) + (plans[r - 1].catchAt !== undefined ? 0.4 : 0) : wp[0][0];
      const lastEv = Math.max(-Infinity, ...evs.filter((t) => t <= P.t0 + 1e-6));
      // separation level 1: this run keeps its authored start (no earlier start into the standing time)
      const earliest = (revert.get(P.t0) ?? 0) >= 1 ? P.t0 : Math.max(prevEnd + o.MIN_IDLE, lastEv + o.EVENT_GAP, 0);
      const anchors = evs.filter((t) => t > P.t0 + 0.04 && t < P.t1 - 0.04);
      const firstA = anchors.length ? anchors[0] : P.t1;
      const {path, sAt} = pathOf(orig, P.t0, P.t1);
      const sA = anchors.length ? sAt(firstA) : path.L;
      const kf = (s: number) => path.kap[Math.min(path.kap.length - 1, Math.round(s / Math.max(1e-9, path.L) * (path.kap.length - 1)))];
      // minimum time of the first stretch at the limits (rough: cap V_CAP, both ends at rest)
      const tmin = (() => { let lo = 0.05, hi = 20; for (let it = 0; it < 30; it++) { const mid = (lo + hi) / 2; if (solveSegment(kf, 0, sA, mid, 0, 0, o).scale > 1.0001) lo = mid; else hi = mid; } return hi; })();
      let end = P.t1;
      if (P.screenBy !== undefined && !anchors.length) end = Math.min(end, P.screenBy);
      const avail = (anchors.length ? firstA : end) - P.t0;
      const need = Math.max(tmin * 1.12, avail);
      let nt0 = P.t0 - (need - avail);
      if (P.screenBy !== undefined && end < P.t1) nt0 = Math.min(nt0, P.t0 - (P.t1 - end));
      nt0 = Math.min(P.t0, Math.max(earliest, nt0));
      if (nt0 < P.t0 - 1e-6) P.rules.push(`start-${(P.t0 - nt0).toFixed(2)}s`);
      if (end < P.t1 && (end - nt0) < 0.7 * (P.t1 - P.t0)) end = P.t1; // no room: keep the authored set time
      P.nt0 = nt0; P.nt1 = end;
    }
    // build the new track as pieces
    const pieces: Piece[] = [];
    let offset: V2 = [0, 0]; // catch overshoot carried to the next run
    let tCursor = wp[0][0];
    let restAt: V2 = [wp[0][1], wp[0][2]];
    const pushIdle = (t0: number, t1: number, at: V2) => { if (t1 > t0 + 1e-6) pieces.push({t0, t1, at: () => at, orig: false}); };
    for (let r = 0; r < plans.length; r++) {
      const P = plans[r];
      if (P.keep && Math.hypot(...offset) < 1e-6) {
        pushIdle(tCursor, P.t0, restAt);
        pieces.push({t0: P.t0, t1: P.t1, at: orig, orig: true, wp: wp.slice(P.i0, P.i1 + 1)});
        R.kept++;
        tCursor = P.t1; restAt = orig(P.t1);
        continue;
      }
      const {path, sAt, vAt} = pathOf(orig, P.t0, P.t1);
      // offset from a previous catch overshoot fades over the first 1.2 m (or half) of this run
      const off0: V2 = [...offset];
      const fade = Math.min(1.2, path.L / 2);
      const base = (s: number): V2 => { const q = pAtS(path, s); const w = 1 - clamp(s / Math.max(1e-6, fade), 0, 1); return [q[0] + off0[0] * w, q[1] + off0[1] * w]; };
      const kf = (s: number) => path.kap[Math.min(path.kap.length - 1, Math.round(s / Math.max(1e-9, path.L) * (path.kap.length - 1)))];
      const build = (extra: number[], meanV = false) => {
        const anchors = [...new Set([...evs.filter((t) => t > P.t0 + 0.04 && t < P.t1 - 0.04), ...extra])].sort((x, y) => x - y)
          .filter((t, i, arr) => t > P.nt0 + 0.04 && t < P.nt1 - 0.04 && (i === 0 || t - arr[i - 1] > 0.05));
        const knots = [{t: P.nt0, s: 0, v: 0}, ...anchors.map((t) => ({t, s: sAt(t), v: t <= P.t0 ? 0 : Math.max(0, vAt(t))})), {t: P.nt1, s: path.L, v: 0}];
        // meanV: a sync anchor (not his own ball event) is crossed at the mean speed of its two stretches, not the authored one
        if (meanV) for (let k = 1; k + 1 < knots.length; k++) if (extra.includes(knots[k].t) && knots[k].v > 0)
          knots[k].v = 0.5 * ((knots[k].s - knots[k - 1].s) / (knots[k].t - knots[k - 1].t) + (knots[k + 1].s - knots[k].s) / (knots[k + 1].t - knots[k].t));
        let vEnd = 0;
        if (P.catchAt !== undefined) { vEnd = Math.min(o.CATCH_V, 0.6 * path.L / (P.nt1 - P.nt0)); knots[knots.length - 1] = {t: P.catchAt, s: path.L, v: vEnd}; }
        const segs: {t0: number; s: number[]}[] = [];
        let scale = 1;
        let chopUsed = '';
        for (let k = 0; k + 1 < knots.length; k++) {
          const A = knots[k], B = knots[k + 1];
          const isLast = k + 2 === knots.length;
          let sol = solveSegment(kf, A.s, B.s, B.t - A.t, A.v, B.v, o);
          if (P.chop && isLast) {
            // chop steps only where the time allows them: full, softer, or none (never at the price of a harder sprint)
            for (const [cv, cd] of [[o.CHOP_V, o.CHOP_D], [2.4, 0.6], [3.2, 0.4]]) {
              const c = solveSegment(kf, A.s, B.s, B.t - A.t, A.v, B.v, o, {from: Math.max(A.s, path.L - Math.min(cd, 0.3 * path.L)), v: cv});
              if (c.scale <= Math.max(1.001, sol.scale)) { sol = c; chopUsed = `chop-${cv}`; break; }
            }
          }
          scale = Math.max(scale, sol.scale);
          segs.push({t0: A.t, s: sol.s});
        }
        const sOf = (t: number) => {
          let g = segs[0];
          for (const x of segs) if (t >= x.t0) g = x;
          const u = clamp((t - g.t0) * 240, 0, g.s.length - 1);
          const i = Math.min(g.s.length - 2, Math.floor(u));
          return g.s[i] + (g.s[i + 1] - g.s[i]) * (u - i);
        };
        return {at: (t: number) => base(sOf(t)), tEnd: knots[knots.length - 1].t, vEnd, scale, chopUsed};
      };
      // ball-event sync: any ball-event moment (anyone's) where the re-timed runner is > EV_TOL m from his authored spot
      // becomes an anchor (authored spot + speed) and the run is solved again
      const extra: number[] = [];
      let B0 = build(extra);
      for (let it = 0; it < 4; it++) {
        const bad = allTimes.filter((t) => t > P.nt0 && t < B0.tEnd && !extra.includes(t))
          .map((t) => ({t, d: Math.hypot(B0.at(t)[0] - orig(t)[0], B0.at(t)[1] - orig(t)[1])})).filter((x) => x.d > o.EV_TOL);
        if (!bad.length) break;
        bad.sort((x, y) => y.d - x.d);
        extra.push(bad[0].t);
        B0 = build(extra);
      }
      if (extra.length) {
        P.rules.push(`sync-anchors-${extra.length}`);
        const alt = build(extra, true);
        if (peakAcc(alt.at, P.nt0, alt.tEnd) < peakAcc(B0.at, P.nt0, B0.tEnd)) { B0 = alt; P.rules.push('mean-speed-anchors'); }
      }
      // never worse than the authored run: if the constrained run does not lower the peak, the authored run is kept
      const before = peakAcc(orig, P.t0, P.t1);
      if (Math.hypot(...offset) < 1e-6 && peakAcc(B0.at, P.nt0, B0.tEnd) > before * 0.95) {
        pushIdle(tCursor, P.t0, restAt);
        pieces.push({t0: P.t0, t1: P.t1, at: orig, orig: true, wp: wp.slice(P.i0, P.i1 + 1)});
        R.kept++;
        R.runs.push({player: id, t0: P.t0, t1: P.t1, nt0: P.t0, nt1: P.t1, len: +path.L.toFixed(2), rules: [...P.rules, 'fallback-authored'],
          peakBefore: +before.toFixed(1), peakPred: +before.toFixed(1), accScale: +B0.scale.toFixed(2)});
        P.nt0 = P.t0; P.nt1 = P.t1; P.chop = false;
        tCursor = P.t1; restAt = orig(P.t1);
        continue;
      }
      if (B0.chopUsed) P.rules.push(B0.chopUsed);
      let at = B0.at;
      const vEnd = B0.vEnd, scale = B0.scale;
      let tEnd = B0.tEnd;
      let rest = base(path.L);
      offset = [0, 0];
      if (P.catchAt !== undefined && vEnd > 0.2) {
        // braking after the catch along the final direction: over <= CATCH_OVER m, speed vEnd -> 0 (s = d(1-(1-u)^2))
        const d = Math.min(o.CATCH_OVER, vEnd * vEnd / (2 * o.CATCH_DEC));
        const q1 = pAtS(path, path.L), q0 = pAtS(path, Math.max(0, path.L - 0.3));
        const h = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]) || 1;
        const dir: V2 = [(q1[0] - q0[0]) / h, (q1[1] - q0[1]) / h];
        const Tb = 2 * d / vEnd;
        const inner = at;
        const tc = P.catchAt;
        const r0 = rest;
        at = (t: number) => {
          if (t <= tc) return inner(t);
          const u = clamp((t - tc) / Tb, 0, 1);
          const su = d * (1 - (1 - u) ** 2);
          return [r0[0] + dir[0] * su, r0[1] + dir[1] * su];
        };
        tEnd = tc + Tb;
        offset = [dir[0] * d, dir[1] * d];
        rest = [rest[0] + offset[0], rest[1] + offset[1]];
        P.rules.push(`overshoot-${d.toFixed(2)}m`);
      }
      pushIdle(tCursor, P.nt0, base(0));
      pieces.push({t0: P.nt0, t1: tEnd, at, orig: false});
      R.changed++;
      R.spans.push({t0: P.nt0, t1: tEnd, key: P.t0});
      R.runs.push({player: id, t0: P.t0, t1: P.t1, nt0: +P.nt0.toFixed(3), nt1: +tEnd.toFixed(3), len: +path.L.toFixed(2), rules: P.rules,
        peakBefore: +peakAcc(orig, P.t0, P.t1).toFixed(1), peakPred: +peakAcc(at, P.nt0, tEnd).toFixed(1), accScale: +scale.toFixed(2)});
      tCursor = tEnd; restAt = rest;
    }
    const lastT = wp[wp.length - 1][0];
    if (Math.hypot(...offset) > 1e-6) restAt = restAt; // overshoot rest stays to the end of the track
    pushIdle(tCursor, Math.max(lastT, tCursor), restAt);
    // dense waypoints
    const nw: Waypoint[] = [];
    const push = (t: number, q: V2) => {
      const w: Waypoint = [+t.toFixed(4), +q[0].toFixed(4), +q[1].toFixed(4)];
      const l = nw[nw.length - 1];
      if (l && w[0] <= l[0] + 1e-6) return;
      nw.push(w);
    };
    for (const pc of pieces) {
      if (pc.orig && pc.wp) { for (const w of pc.wp) push(w[0], [w[1], w[2]]); continue; }
      const q0 = pc.at(pc.t0);
      const isIdle = pieces.indexOf(pc) >= 0 && pc.at(pc.t1)[0] === q0[0] && pc.at(pc.t1)[1] === q0[1] && pc.at((pc.t0 + pc.t1) / 2)[0] === q0[0];
      push(pc.t0, q0);
      if (!isIdle) {
        const n = Math.max(2, Math.ceil((pc.t1 - pc.t0) * o.HZ));
        // knots also at the anchors so the spline passes exactly through the event spots
        const ts = new Set<number>();
        for (let i = 1; i < n; i++) ts.add(pc.t0 + (pc.t1 - pc.t0) * i / n);
        for (const t of evs) if (t > pc.t0 + 0.01 && t < pc.t1 - 0.01) ts.add(t);
        const sorted = [...ts].sort((a, b) => a - b).filter((t, i, a) => i === 0 || t - a[i - 1] > 0.012);
        for (const t of sorted) {
          const q = pc.at(t);
          const l = nw[nw.length - 1];
          if (Math.abs(q[0] - l[1]) < 2e-4 && Math.abs(q[1] - l[2]) < 2e-4) continue; // would read as a stop
          push(t, q);
        }
      }
      push(pc.t1, pc.at(pc.t1));
    }
    if (nw[nw.length - 1][0] < lastT - 1e-6) push(lastT, [nw[nw.length - 1][1], nw[nw.length - 1][2]]);
    if (wp[0][3] === 'fly' && nw.length) nw[0] = [nw[0][0], nw[0][1], nw[0][2], 'fly'];
    R.track = nw;
    // closeout action (high hand, short steps) for chop-step runs without one
    for (const P of plans) {
      if (!P.chop || P.keep) continue;
      const list = acts[id] ?? [];
      if (list.some((a) => (a.type === 'closeout' || a.type === 'contest') && a.from < P.nt1 + 0.3 && a.to > P.nt1 - 0.45)) continue;
      // the stance action of that window keeps its face; the closeout overlays from the last steps
      R.added.push({type: 'closeout', from: +(P.nt1 - 0.45).toFixed(3), to: +(P.nt1 + 0.35).toFixed(3)});
      R.addedLog.push(`${id} closeout ${(P.nt1 - 0.45).toFixed(2)}-${(P.nt1 + 0.35).toFixed(2)}`);
    }
    return R;
  };
  // separation guard: a re-timed run must not bring two bodies closer than SEP_MIN m (centres) where the authored play
  // kept them further apart; such a run goes back to its authored timing and the players are solved again
  // opts.revert (from a body-level QC loop, tools/lab/motion/mv5_bake_safe.py): runs (player -> authored run start times)
  // that must keep their authored timing
  const reverts: Record<string, Map<number, number>> = Object.fromEntries(play.players.map((p) => [p.id, new Map<number, number>((opts.revert?.[p.id] ?? []).map((t) => [t, 2]))]));
  let res: Record<string, PR> = {};
  for (let pass = 0; pass < 6; pass++) {
    res = Object.fromEntries(play.players.map((p) => [p.id, doPlayer(p, reverts[p.id])]));
    const trk = (id: string) => res[id].track ?? play.tracks[id];
    let bad = 0;
    for (const p of play.players) for (const sp of res[p.id].spans) {
      for (let t = sp.t0; t <= sp.t1; t += 1 / 30) {
        const a = posAt(trk(p.id), t), a0 = posAt(play.tracks[p.id], t);
        const hit = play.players.some((q) => {
          if (q.id === p.id) return false;
          const b = posAt(trk(q.id), t), b0 = posAt(play.tracks[q.id], t);
          const dn = Math.hypot(a[0] - b[0], a[1] - b[1]), d0 = Math.hypot(a0[0] - b0[0], a0[1] - b0[1]);
          return dn < Math.min(o.SEP_MIN, d0 - 0.08);
        });
        if (hit) { reverts[p.id].set(sp.key, (reverts[p.id].get(sp.key) ?? 0) + 1); bad++; break; }
      }
    }
    if (!bad) break;
  }
  for (const p of play.players) {
    const R = res[p.id];
    if (R.track) out.tracks[p.id] = R.track;
    report.runs.push(...R.runs); report.kept += R.kept; report.changed += R.changed; report.addedActions.push(...R.addedLog);
    if (R.added.length) acts[p.id] = [...(acts[p.id] ?? []), ...R.added];
    for (const [k, lv] of reverts[p.id]) report.runs.push({player: p.id, t0: k, t1: k, nt0: k, nt1: k, len: 0, rules: [lv >= 2 ? 'separation-authored' : 'separation-no-early-start'], peakBefore: 0, peakPred: 0, accScale: 1});
  }
  // ball-event deviation (every player, every event time): how far the re-timed play moved anyone
  const times = [...new Set((play.ball as BallEvent[]).flatMap((e) => ['t0', 't1', 'from', 'to'].map((k) => (e as Record<string, unknown>)[k]).filter((x): x is number => typeof x === 'number')))].sort((a, b) => a - b);
  for (const p of play.players) {
    for (const t of times) {
      const a = posAt(play.tracks[p.id], t), b = posAt(out.tracks[p.id], t);
      const dev = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (dev > 0.02) report.eventDev.push({t, player: p.id, dev: +dev.toFixed(3)});
      report.maxEventDev = Math.max(report.maxEventDev, +dev.toFixed(3));
    }
  }
  out.motionV5 = {yaw: opts.yaw !== false, version: report.version, limits: {A_PEAK: o.A_PEAK, A_DEC: o.A_DEC, A_LAT: o.A_LAT, V_CAP: o.V_CAP, YAW_CAP: o.YAW_CAP}, source: play.id};
  const flags = out as unknown as Record<string, unknown>;
  if (flags.turnSteps === undefined) flags.turnSteps = true;
  if (flags.turnStepsAccel === undefined) flags.turnStepsAccel = 2.0;
  return {play: out, report};
};
