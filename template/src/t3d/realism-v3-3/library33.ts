// E2A Realism V3.3 (2026-11-22) — copy of the V3.2 library (realism-v3-2/library.ts, untouched) extended for full-court
// plays compiled from data (compile33.ts): several ball windows per player (catch -> pass/shot, start with the ball),
// multi-bounce live dribbles ('dribbleRun'), hand-offs, a 'screen' stance, facing the ball, body profiles (height /
// build / cadence / intensity / handedness) and adaptive catch-and-shoot timing. V3.2 behaviour is NOT changed (its
// own file keeps rendering 'v32').
// --- V3.2 header follows ---
// E2A Realism V3.2 (2026-11-22) — PARAMETRISED motion library. Replaces the per-play hand keys of V3.1 (clips.ts):
// a clip is now BUILT from a short script of reusable primitives on top of the player's tactical track, with
// per-player variation (seed -> timing, amplitude, posture), so two players never repeat the same gesture 1:1.
//
// Primitives (Seg.k)       what the builder derives from it
//   stand   (ready / triple / defense / relaxed / closeout) stance width, pelvis drop, arm mode, facing
//   move    (run / shuffle / backpedal / closeout)          footsteps from the track SPEED: cadence 2.0-4.4 steps/s,
//                                                            duty factor 0.62 (walk) -> 0.30 (sprint), stride length and
//                                                            foot placement from speed; acceleration -> forward lean,
//                                                            deceleration -> counter-lean (both from the track), heading
//                                                            from the velocity (or a facing target for shuffle/backpedal)
//   plant   one forced footstep (side, time): braking heel strike ahead of the body + optional cut (shoulders lead,
//           trunk banks into the new direction, explosive first step = shorter ground contact after it)
//   step    one explicit footstep (jab, step-back, 1-2 stop) with offsets
//   pivot   rotation on the ball of a planted foot
//   catch   hands up 0.45 s before the ball arrives, palms to the ball, give (elbows absorb) 0.38 s, then pocket
//   dribble push / floor / catch times of one bounce
//   pass    ball from the chest pocket to the receiver (arms extend, thumbs down follow-through)
//   jumpshot full cycle from the release time: gather, dip, load, takeoff, rise, release (just before the apex),
//           follow-through, descent, landing (absorption), recovery — ONE phase clock drives legs, pelvis, trunk, arms
//           and ball (motion32.ts shotPhase), flight time from the jump height (ballistic, g = 9.81)
// Output: the Clip32 consumed by motion32.ts (steps, channels, arm / look keys, ball, shot) — pure data, deterministic.
import type {V3} from '../../tactical/geometry.ts';
import type {Play} from '../../tactical/play.ts';
import {posAt, sample} from '../../tactical/play.ts';
import type {ArmKey, Clip31, Key, Step} from '../realism-v3-1/clips.ts';

export type Face = 'path' | 'rim' | string | number;
export type Stance = 'ready' | 'triple' | 'defense' | 'relaxed' | 'closeout' | 'screen' | 'trap' | 'help' | 'boxout' | 'crash' | 'chin';
export type Seg =
  | {k: 'stand'; t0: number; t1: number; pose?: Stance; face?: Face}
  | {k: 'move'; t0: number; t1: number; mode?: 'run' | 'shuffle' | 'backpedal' | 'closeout'; face?: Face; arms?: 'trap' | 'wall' | 'boxout' | 'hands'}
  | {k: 'plant'; t: number; side: 0 | 1; cut?: number; wide?: number}
  | {k: 'step'; side: 0 | 1; lift: number; land: number; f: number; l: number; heel?: number; h?: number; toeOff?: number; yaw?: number}
  | {k: 'pivot'; side: 0 | 1; t0: number; t1: number; dyaw: number}
  | {k: 'catch'; t: number; from?: string; style?: PassStyle}
  | {k: 'dribble'; push: number; floor: number; catch: number}
  | {k: 'dribbleRun'; t0: number; t1: number; hand?: 1 | -1; floors: number[]; /** 2026-12-09 crossovers (dribbleGuard plays): hand switches on the bounce at each time */ cross?: number[]}
  | {k: 'pass'; t: number; to: string; style?: PassStyle; t1?: number}
  | {k: 'jumpshot'; release: number; H?: number; quick?: boolean}
  // E2A Motion Engine V4 (2026-11-28, opt-in primitives; plays that do not use them compile exactly as before):
  //   layup   running one-foot layup: legal 1-2 gather steps while moving, take-off from the foot opposite the hand,
  //           knee drive of the other leg, one-hand release at the hand side, landing and recovery (ONE phase clock)
  //   burst   explosive first step out of a low-speed set: sink, plant the push foot, big forward lean, short quick step
  //   look    a timed gaze target (read the defender, find the passer) for b seconds of blend
  | {k: 'layup'; release: number; H?: number; hand?: 1 | -1}
  | {k: 'burst'; t: number; side: 0 | 1; wide?: number}
  | {k: 'look'; t: number; at: string; b?: number}
  //   open    while running, the hips / chest open toward a target (a roller shows the passer his chest and hands)
  | {k: 'open'; t0: number; t1: number; at: string; max?: number}
  // Rebound IQ (2026-12-04, opt-in primitive; plays without it compile exactly as before):
  //   rebound  two-foot rebound jump on the jump-shot phase clock (dip, load, take-off, rise, apex AT the catch, descent,
  //            landing, absorption); ball = true: both hands meet the ball at its highest point, give, and chin it;
  //            ball = false: a contesting jump (hands go up, nothing is caught)
  | {k: 'rebound'; catch: number; H?: number; ball?: boolean};
export type PassStyle = 'chest' | 'bounce' | 'overhead' | 'handoff';
/** V3.3 body profile: deterministic per player (compile33 derives it from the play: role, height table, seed) */
export type Profile = {height?: number; cadence?: number; intensity?: number; posture?: number; hand?: 1 | -1};
export type Vary = {seed: number; timing?: number; amp?: number; profile?: Profile};
export type ArmKey32 = Omit<ArmKey, 'm'> & {m: ArmKey['m'] | 'closeout' | 'pass' | 'jumpshot' | 'relaxed' | 'screen' | 'handoff' | 'take' | 'layup' | 'trap' | 'wall' | 'boxout' | 'hands' | 'rebound' | 'chin'};
export type Clip32 = Omit<Clip31, 'arms'> & {
  arms: ArmKey32[];
  shot?: {release: number; t0: number; t1: number; H: number; dipT: number; gatherT: number; recoverT: number; armT?: number; quick?: boolean; layup?: {hand: 1 | -1}; reb?: {ball: boolean}};
  pass?: {t: number; to: string};
  stanceW: Key[]; // extra half-width of the stance (m) added to every planted lateral offset
  /** V3.3: every ball window of the player [start, end) with how it starts (catch / start / handoff) and ends */
  windows: {a: number; b: number; start: 'catch' | 'start' | 'handoff'; end: 'pass' | 'shot' | 'handoff' | 'none'; from?: string; to?: string}[];
  dribbles: {t0: number; t1: number; hand: 1 | -1; floors: number[]; push?: number[]; catch?: number[]; cross?: number[]}[];
  passes: {t: number; to: string; style: PassStyle; t1?: number}[];
  catches: {t: number; from?: string; style: PassStyle}[];
  stances: {t0: number; t1: number; pose?: Stance}[];
  profile: Required<Profile>;
  vary: Required<Vary> & {k: {cad: number; lean: number; drop: number; swing: number; width: number}};
  script: Seg[];
  facing: Key[]; // heading used by stand / shuffle / backpedal segments (already merged into heading)
};

const PUSH33 = 0.17; // = motion33 PUSH (leg extension before take-off)
/** V3.3 possession windows from the script: a catch (or the start of a player who has the ball at t = 0) opens one,
 *  the next pass / shot release closes it */
export const windowsOf = (segs: Seg[], shot?: {release: number; reb?: unknown}): Clip32['windows'] => {
  type W = Clip32['windows'][number];
  const opens: {t: number; start: W['start']; from?: string}[] = segs.filter((s): s is Extract<Seg, {k: 'catch'}> => s.k === 'catch').map((s) => ({t: s.t, start: s.style === 'handoff' ? 'handoff' : 'catch', from: s.from}));
  for (const r of segs) if (r.k === 'rebound' && r.ball !== false) opens.push({t: r.catch, start: 'catch'});
  if (shot && (shot as {reb?: unknown}).reb) shot = undefined;
  const closes: {t: number; end: W['end']; to?: string}[] = [
    ...segs.filter((s): s is Extract<Seg, {k: 'pass'}> => s.k === 'pass').map((s) => ({t: s.style === 'handoff' ? s.t1 ?? s.t + 0.2 : s.t, end: (s.style === 'handoff' ? 'handoff' : 'pass') as W['end'], to: s.to})),
    ...(shot ? [{t: shot.release, end: 'shot' as const}] : []),
  ].sort((a, b) => a.t - b.t);
  const startsWithBall = segs.some((s) => (s.k === 'dribbleRun' && s.t0 < 0.05) || (s.k === 'stand' && s.t0 < 0.05 && (s.pose === 'triple' || s.pose === 'chin')));
  if (startsWithBall && (!opens.length || closes.length && closes[0].t < opens[0].t)) opens.unshift({t: 0, start: 'start'});
  opens.sort((a, b) => a.t - b.t);
  const out: W[] = [];
  for (const o of opens) {
    const c = closes.find((x) => x.t > o.t + 1e-6);
    out.push({a: o.t, b: c ? c.t : Infinity, start: o.start, end: c ? c.end : 'none', from: o.from, to: c?.to});
  }
  return out;
};

// ---------------------------------------------------------------- deterministic variation
const hash = (s: number) => {
  let x = Math.imul(s ^ 0x9e3779b9, 0x85ebca6b) >>> 0;
  x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35) >>> 0;
  return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
};
const vr = (seed: number, k: number, amp: number) => (hash(seed * 7919 + k * 104729) * 2 - 1) * amp;

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (x: number) => {
  const u = clamp(x);
  return u * u * (3 - 2 * u);
};
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const RIM: [number, number] = [0, 1.575];

/** biomechanics of locomotion vs speed (m/s): step cadence (steps/s), duty factor (share of the stride a foot is on
 *  the ground), landing offset ahead of the pelvis, swing height — literature ranges: walking 1.8-2 steps/s duty 0.6,
 *  jogging 2.6-2.9 / 0.4, sprint 4-4.5 / 0.28-0.32 */
export const gait = (v: number) => ({
  cad: clamp(1.9 + 0.5 * v, 1.9, 4.4),
  duty: clamp(0.62 - 0.065 * v, 0.3, 0.62),
  fwd: clamp(0.05 + 0.05 * v, 0.05, 0.3),
  h: clamp(0.06 + 0.022 * v, 0.06, 0.17),
});

type Ctx = {play: Play; id: string; dur: number; root: (t: number) => [number, number]; vel: (t: number) => [number, number]; speed: (t: number) => number};
const ctxOf = (play: Play, id: string): Ctx => {
  const tr = play.tracks[id];
  const root = (t: number): [number, number] => {
    const p = posAt(tr, clamp(t, 0, play.duration));
    return [p[0], p[1]];
  };
  const vel = (t: number): [number, number] => {
    const a = root(t - 0.04), b = root(t + 0.04);
    return [(b[0] - a[0]) / 0.08, (b[1] - a[1]) / 0.08];
  };
  return {play, id, dur: play.duration, root, vel, speed: (t) => Math.hypot(...vel(t))};
};

const faceAngle = (c: Ctx, f: Face | undefined, t: number, fallback: number): number => {
  if (f === undefined || f === 'path') return fallback;
  if (typeof f === 'number') return f;
  const r = c.root(t);
  let p: [number, number];
  if (f === 'rim') p = RIM;
  else if (f === 'ball') {
    const b = sample(c.play, clamp(t, 0, c.dur)).ball.pos;
    p = [b[0], b[1]];
    if (Math.hypot(p[0] - r[0], p[1] - r[1]) < 0.4) return fallback; // the holder does not "face" the ball in his hands
  } else {
    const q = posAt(c.play.tracks[f], clamp(t, 0, c.dur));
    p = [q[0], q[1]];
  }
  return Math.atan2(p[1] - r[1], p[0] - r[0]);
};

/** sample a function into monotone-cubic keys every dt (the evaluator interpolates them) */
const keysOf = (f: (t: number) => number, t0: number, t1: number, dt = 0.05): Key[] => {
  const out: Key[] = [];
  for (let t = t0; t <= t1 + 1e-9; t += dt) out.push([Math.round(t * 1000) / 1000, Math.round(f(t) * 10000) / 10000]);
  return out;
};

/** build the Clip32 of player `id` from a script of primitives (sorted by time) */
export const buildClip = (play: Play, id: string, script: Seg[], vary: Vary, label: string): Clip32 => {
  const r3x = (x: number) => Math.round(x * 1000) / 1000;
  const c = ctxOf(play, id);
  const V = {seed: vary.seed, timing: vary.timing ?? 1, amp: vary.amp ?? 1};
  // V3.3 profile: cadence scales the step rate, posture lowers / raises the base drop and lean, intensity the arm swing
  const PF: Required<Profile> = {height: vary.profile?.height ?? 2.0, cadence: vary.profile?.cadence ?? 1, intensity: vary.profile?.intensity ?? 1, posture: vary.profile?.posture ?? 0, hand: vary.profile?.hand ?? 1};
  const K = {cad: (1 + vr(V.seed, 1, 0.05)) * PF.cadence, lean: vr(V.seed, 2, 0.035) * V.amp + 0.04 * PF.posture, drop: vr(V.seed, 3, 0.018) * V.amp + 0.025 * PF.posture, swing: (1 + vr(V.seed, 4, 0.1) * V.amp) * PF.intensity, width: vr(V.seed, 5, 0.018)};
  const segs = [...script];
  const of = <T extends Seg['k']>(k: T) => segs.filter((s) => s.k === k) as Extract<Seg, {k: T}>[];
  const layupSeg = of('layup')[0];
  const rebSeg = of('rebound')[0];
  const shotSeg = of('jumpshot')[0] ?? (layupSeg ? {k: 'jumpshot' as const, release: layupSeg.release, H: layupSeg.H ?? 0.42, quick: false}
    : rebSeg ? {k: 'jumpshot' as const, release: rebSeg.catch - 0.035, H: rebSeg.H ?? 0.5, quick: false} : undefined);
  // ---------------------------------------------------------------- heading (path direction, or facing targets)
  let lastH = faceAngle(c, (segs.find((s) => s.k === 'stand') as {face?: Face} | undefined)?.face ?? 'rim', 0, 0);
  const rawHeading = (t: number): number => {
    const seg = segs.find((s) => (s.k === 'stand' || s.k === 'move') && t >= s.t0 - 1e-6 && t <= s.t1 + 1e-6) as Extract<Seg, {k: 'stand' | 'move'}> | undefined;
    const v = c.vel(t + 0.06); // anticipation: the body turns toward where the track goes 60 ms later
    const sp = Math.hypot(v[0], v[1]);
    const pathH = sp > 0.35 ? Math.atan2(v[1], v[0]) : lastH;
    if (seg?.k === 'move' && (seg.mode === 'shuffle' || seg.mode === 'backpedal')) return faceAngle(c, seg.face ?? 'rim', t, pathH);
    if (seg?.k === 'stand') return faceAngle(c, seg.face, t, lastH);
    const op = segs.find((q): q is Extract<Seg, {k: 'open'}> => q.k === 'open' && t >= q.t0 && t <= q.t1);
    if (op && seg?.k === 'move') return pathH + clamp(wrap(faceAngle(c, op.at, t, pathH) - pathH), -(op.max ?? 1.0), op.max ?? 1.0);
    return seg?.k === 'move' && seg.face && seg.face !== 'path' ? faceAngle(c, seg.face, t, pathH) : pathH;
  };
  const hs: Key[] = [];
  for (let t = 0; t <= c.dur + 1e-9; t += 0.05) {
    const h = rawHeading(t);
    const prev = hs.length ? hs[hs.length - 1][1] : h;
    const u = prev + wrap(h - prev);
    lastH = u;
    hs.push([Math.round(t * 1000) / 1000, u]);
  }
  // pivots override the heading (the body turns with the pivot foot)
  for (const pv of of('pivot')) {
    const h0 = hs.find((k) => k[0] >= pv.t0 - 1e-6)![1];
    for (const k of hs) if (k[0] >= pv.t0) k[1] = h0 + pv.dyaw * smooth((k[0] - pv.t0) / (pv.t1 - pv.t0)) + (k[0] > pv.t1 ? wrap(k[1] - (h0 + pv.dyaw)) * 0 : 0);
    // after the pivot the facing of the following stand segment takes over smoothly (rawHeading already faces it)
  }
  // turn-rate limit 6 rad/s, centred (mean of a forward and a backward rate-limited pass: the turn starts before and
  // ends after the raw switch). A raw facing switch turned the body 99 deg in 0.13 s (QC trio O2 0.73 s, head pop)
  // E2A Natural Pivot System (2026-12-06, Box Elevator V2, opt-in play.turnSteps): a player who turns while STANDING
  // turns at most 3.2 rad/s (~180 deg in 1 s, a pivot / re-facing step pattern) instead of 6 rad/s; the feet follow
  // with auto pivot steps (see below). Default (flag off) is byte-identical.
  const TURN = !!(play as Play & {turnSteps?: boolean}).turnSteps;
  // V3 (2026-12-06, opt-in): play.turnStepsThr overrides the pivot trigger angle (rad, default 0.42 = V2 behaviour)
  const TURN_THR = (play as Play & {turnStepsThr?: number}).turnStepsThr ?? 0.42;
  const standAt = (t: number) => c.speed(t) < 0.45 && !segs.some((q) => q.k === 'move' && t >= q.t0 && t <= q.t1);
  {
    // V4 (2026-12-07, 2-3 Zone V2, opt-in play.turnStepsAccel = m/s): the same capped turn rate also while the player is
    // still slower than this (first steps of a move): the hips no longer whip round over the planted feet at a start
    const ACC = (play as Play & {turnStepsAccel?: number}).turnStepsAccel ?? 0;
    const Wk = hs.map((k) => (TURN && (standAt(k[0]) || (ACC > 0 && c.speed(k[0]) < ACC)) ? 3.2 : 6) * 0.05);
    const fw = hs.map((k) => k[1]), bw = hs.map((k) => k[1]);
    for (let i = 1; i < fw.length; i++) fw[i] = fw[i - 1] + clamp(fw[i] - fw[i - 1], -Wk[i], Wk[i]);
    for (let i = bw.length - 2; i >= 0; i--) bw[i] = bw[i + 1] + clamp(bw[i] - bw[i + 1], -Wk[i], Wk[i]);
    hs.forEach((k, i) => (k[1] = (fw[i] + bw[i]) / 2));
  }
  // light smoothing (3-tap) so the heading has no corners
  const heading: Key[] = hs.map((k, i) => [k[0], i === 0 || i === hs.length - 1 ? k[1] : (hs[i - 1][1] + 2 * k[1] + hs[i + 1][1]) / 4] as Key);
  const hAt = (t: number) => {
    const i = Math.max(0, Math.min(heading.length - 1, Math.round(t / 0.05)));
    return heading[i][1];
  };
  // ---------------------------------------------------------------- footsteps
  const steps: Step[] = [];
  const forced = [...of('plant').map((p) => ({t: p.t, side: p.side, p})), ...of('step').map((s) => ({t: s.land, side: s.side, s})),
    // V4 burst: the push foot is planted wide and slightly behind the hips (it does not brake, it drives)
    ...of('burst').map((b) => ({t: b.t, side: b.side, s: {k: 'step' as const, side: b.side, lift: b.t - 0.22, land: b.t, f: -0.06, l: (b.side === 0 ? -1 : 1) * (b.wide ?? 0.3), heel: 0.0, h: 0.06, toeOff: 0.7}}))].sort((a, b) => a.t - b.t);
  let lastSide: 0 | 1 = 1; // the first auto step is made with the left foot unless forced otherwise
  const lastLand: [number, number] = [-1, -1];
  const lastSpot: [[number, number] | null, [number, number] | null] = [null, null];
  const push = (st: Step) => {
    steps.push(st);
    lastLand[st.s] = st.land;
    lastSide = st.s;
    const r = c.root(st.land), v = c.vel(st.land), n = Math.hypot(v[0], v[1]);
    lastSpot[st.s] = n > 0.3 ? [r[0] + (v[0] / n) * st.f, r[1] + (v[1] / n) * st.f] : r;
  };
  // a planted foot leaves before the pelvis outruns it: the leg reaches ~0.5 m behind the hips at toe-off (QC: a
  // 0.69 m trailing foot at 2.75 s dragged the pelvis 19 cm down, then released it in 3 frames)
  const BEHIND = 0.5;
  // E2A Leg Fix (2026-12-16, E2AL-006 V4, opt-in play.v33legs): while a player BRAKES the step rate follows the
  // fastest speed of the last 0.5 s (peak hold), not the instantaneous speed. A runner who stops from 5.7 m/s keeps his
  // cadence and shortens his steps (stutter steps); before, the cadence fell with the speed, the last planted foot was
  // left ~1 m behind the hips and the leg-reach cap pulled the pelvis to the floor (owner review 006 3:10: defenders
  // "trip and fall" at the end of every sprint back). Accelerations and steady runs are unchanged.
  const STRIDE = !!(play as Play & {v33legs?: boolean}).v33legs;
  const cadSp = (t: number) => {
    if (!STRIDE) return c.speed(t);
    let m = c.speed(t);
    for (let u = 0.05; u <= 0.5 + 1e-9; u += 0.05) m = Math.max(m, c.speed(t - u) * (1 - 0.6 * (u / 0.5) ** 2));
    return m;
  };
  const reachLift = (s: 0 | 1, prev: number, lift: number) => {
    const sp = lastSpot[s];
    if (prev < 0 || !sp) return lift;
    for (let t = prev + 0.1; t < lift; t += 0.005) {
      const r = c.root(t);
      if (Math.hypot(r[0] - sp[0], r[1] - sp[1]) > BEHIND) return t;
    }
    return lift;
  };
  for (const mv of of('move')) {
    const mode = mv.mode ?? 'run';
    // anchors inside this move: forced steps, and the end of the move
    const fz = forced.filter((f) => f.t > mv.t0 + 0.05 && f.t <= mv.t1 + 0.02);
    let ta = mv.t0;
    // V4: a run that ends in a layup take-off has no closing step (the take-off foot is already planted)
    const tkL = layupSeg ? layupSeg.release + 0.035 - Math.sqrt((2 * (layupSeg.H ?? 0.42)) / 9.81) : -9;
    const endsInLayup = Math.abs(mv.t1 - tkL) < 0.05;
    const marks = [...fz.map((f) => ({t: f.t, side: f.side as 0 | 1 | -1, f})), ...((fz.length && Math.abs(fz[fz.length - 1].t - mv.t1) < 0.03) || endsInLayup ? [] : [{t: mv.t1, side: -1 as const, f: undefined}])];
    for (const mk of marks) {
      // integrate the cadence over [ta, mk.t]
      let ph = 0;
      for (let t = ta; t < mk.t; t += 0.01) ph += gait(cadSp(t)).cad * K.cad * 0.01;
      let n = Math.max(1, Math.round(ph));
      // side parity: the forced foot lands last
      const firstSide = (1 - lastSide) as 0 | 1;
      const sideOfLast = (n % 2 === 1 ? firstSide : lastSide) as 0 | 1;
      if (mk.side !== -1 && sideOfLast !== mk.side) n = n > 1 && ph < n ? n - 1 : n + 1;
      if (mk.side === -1 && c.speed(mk.t) < 0.3 && n > 1) {
        // a move that ends at rest finishes with both feet down (the last step closes the stance)
      }
      const nAuto = mk.side === -1 ? n : n - 1;
      // landings at equal cadence phase
      const landAt: number[] = [];
      let acc = 0, k = 1;
      for (let t = ta; t < mk.t && k <= nAuto; t += 0.005) {
        acc += gait(cadSp(t)).cad * K.cad * 0.005 * (n / Math.max(1e-6, ph));
        if (acc >= k) {
          landAt.push(t);
          k++;
        }
      }
      while (landAt.length < nAuto) landAt.push(mk.t - 0.02 * (nAuto - landAt.length));
      for (const tl of landAt) {
        const s = (1 - lastSide) as 0 | 1;
        const v = c.speed(tl);
        const g = gait(v);
        const gT = STRIDE ? gait(cadSp(tl)) : g; // timing (swing / duty) from the held cadence, geometry from the real speed
        const T = 2 / (gT.cad * K.cad);
        const prev = lastLand[s];
        let lift = prev < 0 ? Math.max(ta, tl - 0.3) : Math.max(prev + gT.duty * T, tl - (1 - gT.duty) * T);
        lift = Math.min(lift, tl - 0.12);
        lift = Math.max(tl - Math.max(0.38, (1 - gT.duty) * T + 0.04), reachLift(s, prev, lift)); // never a floating swing
        if (prev >= 0) lift = Math.max(lift, prev + 0.08);
        const sg = s === 0 ? -1 : 1;
        const first = steps.length === 0 || tl - mv.t0 < 0.35;
        if (mode === 'shuffle') {
          push({s, lift, land: tl, f: 0.02, l: sg * (0.27 + K.width), h: 0.05, heel: 0, toeOff: 0.15});
        } else if (mode === 'backpedal') {
          push({s, lift, land: tl, f: -0.05, l: sg * (0.15 + K.width), h: 0.07, toeOff: 0.25});
        } else {
          const acc0 = (c.speed(tl + 0.05) - c.speed(tl - 0.05)) / 0.1;
          const brake = acc0 < -3.5;
          // V4: while an 'open' seg turns the body away from the path (opening to the passer on the move) the stride is
          // still placed along the TRAVEL direction (dir); placed along the body heading it landed behind the hips
          const vv = c.vel(tl), pH = Math.atan2(vv[1], vv[0]);
          const opn = segs.some((q) => q.k === 'open' && tl >= q.t0 - 0.1 && tl <= q.t1 + 0.1) && Math.hypot(vv[0], vv[1]) > 0.35 && Math.abs(wrap(hAt(tl) - pH)) > 0.5;
          push({s, lift, land: tl, f: g.fwd + (brake ? 0.14 : 0) + (first ? -0.04 : 0), l: sg * (0.085 + 0.6 * K.width), h: g.h, heel: brake ? -0.2 : v > 3 ? 0.1 : 0.03, toeOff: v > 2 ? 0.55 : 0.4, ...(opn ? {dir: pH} : {})});
        }
      }
      if (mk.f && mk.side !== -1) {
        const f0 = mk.f as {p?: Extract<Seg, {k: 'plant'}>; s?: Extract<Seg, {k: 'step'}>};
        const s = mk.side as 0 | 1;
        const v = c.speed(mk.t - 0.1);
        const g = gait(Math.max(v, 1));
        const prev = lastLand[s];
        const T = 2 / (g.cad * K.cad);
        if (f0.p) {
          const sg = s === 0 ? -1 : 1;
          let lift = prev < 0 ? mk.t - 0.3 : Math.max(prev + g.duty * T, mk.t - 0.32);
          lift = Math.min(lift, mk.t - 0.14);
          lift = Math.max(prev + 0.08, mk.t - 0.4, reachLift(s, prev, lift));
          // braking plant: wide, ahead, turned into the cut, heel strike
          push({s, lift, land: mk.t, f: 0.36, l: sg * (f0.p.wide ?? 0.36), yaw: (f0.p.cut ?? 0) * 0.35, heel: -0.22, h: 0.11});
        } else if (f0.s) {
          const st = f0.s;
          push({s, lift: Math.max(prev + 0.08, st.land - 0.4, Math.min(st.lift, reachLift(s, prev, st.lift))), land: st.land, f: st.f, l: st.l, heel: st.heel, h: st.h, toeOff: st.toeOff, yaw: st.yaw});
        }
      }
      ta = mk.t;
    }
  }
  // explicit steps outside move segments
  for (const st of of('step')) if (!steps.some((x) => Math.abs(x.land - st.land) < 1e-6 && x.s === st.side)) push({s: st.side, lift: st.lift, land: st.land, f: st.f, l: st.l, heel: st.heel, h: st.h, toeOff: st.toeOff, yaw: st.yaw});
  // the jump shot: both feet leave at takeoff, land on the balls of the feet, slightly forward and wider
  let shot: Clip32['shot'];
  if (shotSeg) {
    const H = shotSeg.H ?? 0.46;
    const Tf = 2 * Math.sqrt((2 * H) / 9.81);
    const t0 = shotSeg.release + 0.035 - Tf / 2; // release 35 ms before the apex
    const t1 = t0 + Tf;
    // V3.3: catch-and-shoot timing adapts to the time the play gives after the catch (the dip IS the catch absorption
    // when the release comes < 1 s after the catch); the fixed 1.05 s gather of V3.2 started the shot before the catch
    const lastCatch = Math.max(-Infinity, ...of('catch').map((x) => x.t).filter((x) => x < shotSeg.release));
    // 2026-12-09 (dribbleGuard, E2AL-004 drop pull-up): a shot off the dribble starts its arms at the pick-up, never inside
    // the live dribble (armT up to 1.05 s before the take-off took the arms off the ball for the last bounces)
    const lastDrib = (play as Play & {dribbleGuard?: boolean}).dribbleGuard
      ? Math.max(-Infinity, ...of('dribbleRun').map((x) => x.t1).filter((x) => x < shotSeg.release + 1e-6)) : -Infinity;
    const armT = Math.max(t0 - 1.05, Number.isFinite(lastCatch) ? lastCatch + 0.02 : -Infinity, Number.isFinite(lastDrib) ? lastDrib - 0.06 : -Infinity);
    // quick catch-and-shoot (catch < ~0.4 s before the takeoff): the legs start the dip DURING the 1-2 hop, before the
    // ball is in the hands (armT = when the hands own the shot); otherwise gather = armT as in V3.2
    const gatherT = shotSeg.quick ? Math.min(armT, t0 - PUSH33 - 0.24) : armT;
    const dipT = Math.max(t0 - 0.5, gatherT + 0.35 * (t0 - PUSH33 - gatherT));
    shot = {release: shotSeg.release, t0, t1, H, dipT, gatherT, recoverT: t1 + 0.55, armT, quick: !!shotSeg.quick};
    if (rebSeg && !of('jumpshot').length && !layupSeg) {
      // Rebound IQ: the catch is AT the apex (release = catch - 35 ms keeps the shot clock's apex on the catch); the
      // hands start rising with the load, 0.55 s before the take-off; the dip is a quick counter-movement (0.35 s)
      shot.release = rebSeg.catch;
      shot.reb = {ball: rebSeg.ball !== false};
      shot.armT = t0 - 0.55;
      shot.gatherT = t0 - 0.55;
      shot.dipT = t0 - PUSH33 - 0.3;
      shot.recoverT = t1 + 0.5;
    }
    if (layupSeg) {
      // V4 layup: the gather starts at the catch (or 0.45 s before the take-off), the dip is the penultimate step (short);
      // take-off foot = opposite the finishing hand, it trails and lands last; the other knee drives up and lands first
      const hand = layupSeg.hand ?? 1;
      const tk: 0 | 1 = hand === 1 ? 0 : 1; // right hand -> left foot take-off
      const kd = (1 - tk) as 0 | 1;
      shot.layup = {hand};
      shot.gatherT = Math.max(Number.isFinite(lastCatch) ? Math.max(lastCatch + 0.02, t0 - 0.62) : t0 - 0.45, Number.isFinite(lastDrib) ? Math.min(lastDrib - 0.06, t0 - 0.2) : -Infinity);
      shot.armT = shot.gatherT;
      shot.dipT = Math.max(shot.gatherT + 0.05, t0 - PUSH33 - 0.12);
      shot.recoverT = t1 + 0.5;
      const sk = (sd: 0 | 1) => (sd === 0 ? -1 : 1);
      push({s: tk, lift: t0, land: t1 + 0.07, f: 0.16, l: sk(tk) * (0.15 + K.width), heel: 0.35, air: true});
      push({s: kd, lift: t0 - 0.1, land: t1, f: 0.3, l: sk(kd) * (0.14 + K.width), heel: 0.25, air: true, kd: 0.42} as Step);
    } else {
      push({s: 1, lift: t0, land: t1, f: 0.08, l: 0.17 + K.width, heel: 0.3, air: true});
      push({s: 0, lift: t0, land: t1, f: 0.06, l: -0.17 - K.width, heel: 0.3, air: true});
    }
  }
  // E2A Natural Pivot System (opt-in play.turnSteps): while standing, when the body heading has turned more than 24 deg
  // away from a planted foot, that foot is picked up and re-placed under the new heading (short, low pivot step,
  // 0.2 s, one foot at a time, the other foot keeps the weight). Hips never turn over locked feet (QC twist), and a
  // screener re-facing his defender takes 2-4 small steps like a real one. Jump shots / layups keep their own feet.
  if (TURN) {
    const busy = (s: 0 | 1, a: number, b: number) => steps.some((x) => x.s === s && x.lift < b + 0.06 && x.land > a - 0.06);
    const airW = shot ? [shot.t0 - 0.3, shot.recoverT] : null;
    const yawAt = (s: 0 | 1, t: number) => {
      const last = steps.filter((x) => x.s === s && x.land <= t).sort((a, b) => b.land - a.land)[0];
      return hAt(last ? last.land : 0);
    };
    let lastAuto = -1;
    const auto: Step[] = [];
    for (let t = 0.1; t < c.dur - 0.25; t += 0.02) {
      if (!standAt(t) || !standAt(t + 0.2)) continue;
      if (airW && t > airW[0] && t < airW[1]) continue;
      if (t < lastAuto + 0.18) continue;
      const h = hAt(t + 0.1);
      const dv = ([0, 1] as const).map((s) => Math.abs(wrap(h - yawAt(s, t))));
      const s = (dv[0] >= dv[1] ? 0 : 1) as 0 | 1;
      if (dv[s] < TURN_THR) continue;
      if (busy(s, t, t + 0.2) || busy((1 - s) as 0 | 1, t, t + 0.2)) continue;
      const st: Step = {s, lift: r3x(t), land: r3x(t + 0.2), f: 0, l: 0, h: 0.045, heel: 0, toeOff: 0.12};
      steps.push(st);
      auto.push(st);
      steps.sort((a, b) => a.land - b.land || a.s - b.s);
      lastAuto = t;
    }
  }
  steps.sort((a, b) => a.land - b.land || a.s - b.s);
  // sanity: per foot, lift after the previous landing of that foot
  for (const s of [0, 1] as const) {
    const fs = steps.filter((x) => x.s === s);
    for (let i = 1; i < fs.length; i++) if (fs[i].lift < fs[i - 1].land + 0.06) fs[i].lift = Math.min(fs[i].land - 0.1, fs[i - 1].land + 0.06);
  }
  // E2A Leg Fix (opt-in play.v33legs): REACH GUARANTEE. A planted foot is picked up before the hips travel more than
  // REACH from it (the leg-reach cap in motion33 otherwise drops the pelvis toward the floor to keep the foot: the
  // "trip and fall" of the owner review). The lift moves earlier (the swing gets longer); a swing that would then last
  // more than 0.5 s gets an extra catch-up step of the OTHER foot in the middle, so the body never floats.
  if (STRIDE) {
    // 2026-12-20 (E2AL-052 V4): optional per-play reach (play.v33legsReach, default 0.6 = the 006 V4 value, bit-identical)
    const REACH = (play as Play & {v33legsReach?: number}).v33legsReach ?? 0.6;
    const JMP = !!(play as Play & {v33legsJump?: boolean}).v33legsJump;
    const spotOf = (st: Step): [number, number] => {
      const r = c.root(st.land), hd = st.dir ?? hAt(st.land);
      return [r[0] + Math.cos(hd) * st.f + Math.sin(hd) * st.l, r[1] + Math.sin(hd) * st.f - Math.cos(hd) * st.l]; // right(h) = (sin h, -cos h)
    };
    const inJump = (t: number) => !!shot && t > shot.t0 - 0.35 && t < shot.t1 + 0.1;
    for (let pass = 0; pass < 3; pass++) {
      let changed = false;
      for (const s of [0, 1] as const) {
        // the foot planted from the start (clip.init, anchored at t = 0) is the first "previous step" of each side
        const init: Step = {s, lift: -1, land: 0, f: s === 0 ? 0.04 : -0.08, l: s === 0 ? -0.17 - 0.5 * K.width : 0.19 + 0.5 * K.width};
        const fs = [init, ...steps.filter((x) => x.s === s).sort((a, b) => a.land - b.land)];
        for (let i = 0; i + 1 < fs.length; i++) {
          const a = fs[i], b = fs[i + 1];
          // 2026-12-20 (E2AL-052 V4, opt-in play.v33legsJump): the guarantee also covers the foot that lands from a jump
          // (a.air) and the last planted foot before a take-off (b.air / pre-jump window): a rebounder who crashes and
          // jumps, or lands and runs, dragged that foot up to 0.9 m (SLIDE 2-4 m/s, owner 052 3:58 A5)
          if (JMP ? (a.air && b.air) : (a.air || b.air || inJump(b.lift))) continue;
          const sp = spotOf(a);
          let tR = -1;
          for (let t = a.land + 0.06; t < b.lift; t += 0.01) {
            const r = c.root(t);
            if (Math.hypot(r[0] - sp[0], r[1] - sp[1]) > REACH) { tR = t; break; }
          }
          if (tR < 0) continue;
          if (JMP && shot && b.air) {
            // the take-off is fixed: an extra gather step of this foot lands under the hips before the jump
            const sg = s === 0 ? -1 : 1;
            let tl = Math.max(a.land + 0.08, tR - 0.04);
            for (const o2 of steps) if (o2.s !== s && !o2.air && o2.lift < tl + 0.14 && o2.land > tl - 0.03) tl = Math.max(tl, o2.land + 0.03);
            const tland = Math.min(tl + 0.24, shot.t0 - 0.06);
            if (tland - tl < 0.14) continue;
            if (steps.some((o2) => o2.s === s && !o2.air && o2.lift < tland && o2.land > tl)) continue;
            steps.push({s, lift: r3x(tl), land: r3x(tland), f: 0.02, l: sg * (0.15 + K.width), h: 0.06, heel: 0, toeOff: 0.3});
            steps.sort((p2, q2) => p2.land - q2.land || p2.s - q2.s);
            changed = true;
            continue;
          }
          let nl = Math.max(a.land + 0.08, tR - 0.04);
          // below running speed the other foot must be down when this one lifts (no hop): wait for its landing
          // (when waiting would leave the foot too far, the other foot lands sooner instead: shorter swing >= 0.2 s)
          if (c.speed(nl) < 2.5) for (const o2 of steps) if (o2.s !== s && o2.lift < nl && o2.land > nl - 0.03) {
            if (o2.land + 0.03 <= tR + 0.04) nl = Math.max(nl, o2.land + 0.03);
            else if (!o2.air) {
              o2.land = r3x(Math.max(o2.lift + 0.2, nl - 0.03));
              nl = Math.max(nl, o2.land + 0.03);
            }
          }
          if (nl >= b.lift - 0.005) continue;
          if (JMP && c.speed(nl) < 2.5) {
            // (v33legsJump) the other foot is about to lift: lifting this one now would put both feet in the air at a
            // walk / jog (a hop). This foot takes a short step BEFORE the other one lifts instead (start of a run).
            const o2 = steps.find((x) => x.s !== s && !x.air && x.lift > nl - 0.01 && x.lift < nl + 0.25 && x.land < b.land);
            if (o2) {
              const sg = s === 0 ? -1 : 1;
              const tl = Math.max(a.land + 0.08, o2.lift - 0.3), tland = o2.lift - 0.02;
              if (tland - tl >= 0.14 && !steps.some((x) => x.s === s && x.lift < tland && x.land > tl)) {
                steps.push({s, lift: r3x(tl), land: r3x(tland), f: 0.12, l: sg * (0.12 + 0.5 * K.width), h: 0.07, heel: 0.05, toeOff: 0.35});
                steps.sort((p2, q2) => p2.land - q2.land || p2.s - q2.s);
                changed = true;
                continue;
              }
            }
          }
          b.lift = r3x(nl);
          // the swing that starts earlier also lands earlier (a normal 0.26-0.34 s swing), never before the other
          // foot's landing that precedes it (the feet keep alternating): no floating foot, no double flight at low speed
          const other = steps.filter((x) => x.s !== s && x.land < b.land - 1e-6).sort((p2, q2) => q2.land - p2.land)[0];
          const sw = clamp(0.26 + 0.04 * (1 - c.speed(nl) / 5), 0.26, 0.34);
          const nland = Math.max(nl + sw, other ? other.land + 0.06 : -1);
          if (nland < b.land - 0.02) b.land = r3x(nland);
          changed = true;
        }
        // the LAST planted foot of this side (no later step): a closing step when the hips leave it (a run / backpedal
        // that ends in a stand left the trailing foot 0.8 m away for the rest of the play: a frozen lunge, pelvis -0.3 m)
        const last = fs[fs.length - 1];
        if (!last.air && !inJump(last.land + 0.1)) {
          const sp = spotOf(last);
          for (let t = last.land + 0.06; t < c.dur - 0.3; t += 0.01) {
            const r = c.root(t);
            if (Math.hypot(r[0] - sp[0], r[1] - sp[1]) <= REACH) continue;
            if (inJump(t) || inJump(t + 0.3)) break;
            const sg = s === 0 ? -1 : 1;
            let tl = t - 0.04;
            for (const o2 of steps) if (o2.s !== s && o2.lift < tl + 0.02 && o2.land > tl - 0.03) tl = Math.max(tl, o2.land + 0.03);
            t = tl + 0.04;
            steps.push({s, lift: r3x(tl), land: r3x(t + 0.26), f: 0.02, l: sg * (0.15 + K.width), h: 0.06, heel: 0, toeOff: 0.3});
            steps.sort((a, b) => a.land - b.land || a.s - b.s);
            changed = true;
            break;
          }
        }
      }
      if (!changed) break;
    }
  }
  // ---------------------------------------------------------------- stance width (wider in defense / triple threat)
  const stanceOf = (x: number): Stance | undefined => {
    const t = clamp(x, 0, c.dur);
    return (segs.find((s) => s.k === 'stand' && t >= s.t0 - 1e-6 && t <= s.t1 + 1e-6) as {pose?: Stance} | undefined)?.pose;
  };
  // stance changes (ready -> defense, ...) are low-passed over +-0.24 s: a step in the pelvis drop popped the hips
  // (QC 11.10 s: 16 cm in 2 frames)
  const lowpass = (f: (t: number) => number) => (t: number) => {
    let a = 0, w = 0;
    for (let k = -4; k <= 4; k++) {
      const q = Math.exp(-((k / 2.5) ** 2));
      a += q * f(t + k * 0.06);
      w += q;
    }
    return a / w;
  };
  const widthOf = (t: number) => {
    const p = stanceOf(t);
    return p === 'boxout' ? 0.17 : p === 'crash' ? 0.12 : p === 'chin' ? 0.13 : p === 'trap' ? 0.18 : p === 'help' ? 0.15 : p === 'defense' ? 0.14 : p === 'screen' ? 0.15 : p === 'closeout' ? 0.08 : p === 'triple' ? 0.06 : p === 'ready' ? 0.04 : 0;
  };
  const stanceW = keysOf((t) => (widthOf(t - 0.15) + widthOf(t) + widthOf(t + 0.15)) / 3, 0, c.dur, 0.1);
  // ---------------------------------------------------------------- trunk / pelvis channels from the track and segments
  const accAt = (t: number) => (c.speed(t + 0.08) - c.speed(t - 0.08)) / 0.16;
  const plants = of('plant');
  const catches = of('catch');
  const leanF = (t: number) => {
    const v = c.speed(t);
    // acceleration leans forward, braking counter-leans (the trunk resists the deceleration), both low-passed
    let a = 0;
    for (const d of [-0.1, -0.05, 0, 0.05, 0.1]) a += accAt(t + d) / 5;
    let L = 0.1 + 0.035 * Math.min(v, 6) + 0.05 * clamp(a, -6, 6);
    const p = stanceOf(t);
    if (p === 'defense') L = 0.34;
    else if (p === 'boxout') L = 0.3; // Rebound IQ: sit, hips back, chest up
    else if (p === 'crash') L = 0.24;
    else if (p === 'chin') L = 0.24;
    else if (p === 'screen') L = 0.14;
    else if (p === 'triple') L = 0.26;
    else if (p === 'ready') L = 0.2;
    else if (p === 'closeout') L = 0.12;
    else if (p === 'trap') L = 0.22; // V4: chest up, hips back, hands high (the pass over the top is taken away)
    else if (p === 'help') L = 0.3;
    // V4 burst: sink before the push, the trunk drives forward through the first two steps
    for (const bu of of('burst')) L += -0.06 * Math.exp(-(((t - bu.t + 0.12) / 0.1) ** 2)) + 0.3 * Math.exp(-(((t - bu.t - 0.22) / 0.2) ** 2));
    // V3.3: same counter-lean / drive, spread over +-0.13 s (the head popped 60-115 m/s^2 on every plant in V3.2)
    for (const pl of plants) L -= 0.2 * Math.exp(-(((t - pl.t + 0.02) / 0.13) ** 2)); // counter-lean on the plant
    for (const pl of plants) L += 0.16 * Math.exp(-(((t - pl.t - 0.24) / 0.13) ** 2)); // explosive first step after it
    for (const ct of catches) L += 0.08 * Math.exp(-(((t - ct.t - 0.15) / 0.15) ** 2)); // the catch loads forward
    return clamp(L + K.lean, -0.3, 0.6);
  };
  const dropF = (t: number) => {
    const v = c.speed(t);
    const p = stanceOf(t);
    let d = p === 'boxout' ? 0.24 : p === 'crash' ? 0.15 : p === 'chin' ? 0.16 : p === 'trap' ? 0.2 : p === 'help' ? 0.23 : p === 'defense' ? 0.22 : p === 'screen' ? 0.15 : p === 'triple' ? 0.15 : p === 'ready' ? 0.1 : p === 'closeout' ? 0.12 : p === 'relaxed' ? 0.02 : 0.05 + 0.012 * Math.min(v, 6);
    for (const pl of plants) d += 0.1 * Math.exp(-(((t - pl.t - 0.03) / 0.12) ** 2)); // centre of mass drops on the plant
    for (const ct of catches) d += 0.05 * Math.exp(-(((t - ct.t - 0.12) / 0.13) ** 2)); // elbows and knees absorb the catch
    for (const bu of of('burst')) d += 0.09 * Math.exp(-(((t - bu.t + 0.05) / 0.14) ** 2)); // V4: load the hips before the first step
    return Math.max(0, d + K.drop);
  };
  // shoulders lead turns / cuts: the chest offset anticipates the heading change by ~0.15 s
  const chestF = (t: number) => {
    const ahead = wrap(hAt(t + 0.18) - hAt(t));
    let ch = clamp(0.8 * ahead, -0.5, 0.5);
    for (const pl of plants) if (pl.cut) ch += 0.45 * Math.sign(pl.cut) * Math.exp(-(((t - pl.t + 0.05) / 0.14) ** 2));
    return ch;
  };
  const rollF = (t: number) => {
    let r = 0;
    for (const pl of plants) if (pl.cut) r += 0.24 * Math.sign(pl.cut) * Math.exp(-(((t - pl.t - 0.12) / 0.18) ** 2)); // bank into the cut
    // banking in curved running: lean into the turn (v^2 / R ~ v * dheading/dt)
    const v = c.speed(t);
    const om = wrap(hAt(t + 0.05) - hAt(t - 0.05)) / 0.1;
    return clamp(r + 0.05 * v * om, -0.35, 0.35);
  };
  const pelvisRollF = (t: number) => {
    let r = 0;
    for (const pl of plants) r += -0.1 * (pl.side === 1 ? 1 : -1) * Math.exp(-(((t - pl.t - 0.05) / 0.12) ** 2));
    return r;
  };
  // the jump shot owns lean / drop during its cycle (motion32 shotPhase); keep the keys neutral there
  const inShot = (t: number) => !!shot && t > shot.gatherT && t < shot.recoverT;
  const lean = keysOf(lowpass((t) => (inShot(t) ? 0.12 : leanF(t))), 0, c.dur);
  const drop = keysOf(lowpass((t) => (inShot(t) ? 0.1 : dropF(t))), 0, c.dur);
  const chest = keysOf((t) => (inShot(t) ? 0.12 : chestF(t)), 0, c.dur);
  const roll = keysOf(rollF, 0, c.dur);
  const pelvisRoll = keysOf(pelvisRollF, 0, c.dur);
  // ---------------------------------------------------------------- arms
  const jt = (k: number) => vr(V.seed, 50 + k, 0.025) * V.timing; // small timing variation of free arm changes
  const arms: ArmKey32[] = [];
  const timeline: {t: number; m: ArmKey32['m']; b: number}[] = [];
  for (const s of segs) {
    if (s.k === 'stand') timeline.push({t: s.t0, m: s.pose === 'boxout' ? 'boxout' : s.pose === 'crash' ? 'hands' : s.pose === 'chin' ? 'chin' : s.pose === 'trap' ? 'trap' : s.pose === 'help' ? 'wall' : s.pose === 'defense' ? 'defense' : s.pose === 'screen' ? 'screen' : s.pose === 'triple' ? 'triple' : s.pose === 'closeout' ? 'closeout' : s.pose === 'relaxed' ? 'relaxed' : 'ready', b: 0.35});
    // 2026-12-15 (opt-in play.v33faceUp): an ATTACKER's shuffle (ball handler's sell step facing the rim) keeps the run
    // arms (the dribble owns the ball arm); without the flag every shuffle is a defender's and keeps the defense arms
    const offShuffle = s.k === 'move' && s.mode === 'shuffle' && !!(play as Play & {v33faceUp?: boolean}).v33faceUp && play.players.find((q) => q.id === id)?.team !== 'X';
    if (s.k === 'move') timeline.push({t: s.t0 + jt(timeline.length), m: s.arms ? s.arms : s.mode === 'shuffle' && !offShuffle ? 'defense' : s.mode === 'closeout' ? 'closeout' : 'run', b: 0.25});
    if (s.k === 'plant') timeline.push({t: s.t - 0.3, m: 'brake', b: 0.18}, {t: s.t + 0.14, m: 'run', b: 0.22});
    if (s.k === 'catch' && s.style === 'handoff') timeline.push({t: s.t - 0.42, m: 'take', b: 0.3}, {t: s.t, m: 'give', b: 0}, {t: s.t + 0.3, m: 'pocket', b: 0.2});
    else if (s.k === 'catch') timeline.push({t: s.t - 0.45, m: 'reach', b: 0.3}, {t: s.t, m: 'give', b: 0}, {t: s.t + 0.42, m: 'pocket', b: 0.2});
    if (s.k === 'dribbleRun') timeline.push({t: s.t0, m: 'dribble', b: s.t0 < 0.05 ? 0 : 0.2}, {t: s.t1, m: 'gather', b: 0.22});
    // V3.3: the gather after a bounce blends over 0.25 s (0.08 s in V3.2 = the 994 m/s^2 wrist pop at the pick-up)
    // and the dribble mode owns the ball 0.18 s BEFORE the push (V3.2 switched jab -> dribble AT the push, while the
    // ball already falls: 900 m/s^2 wrist pop at 6.10 s in V3.3's first pass)
    if (s.k === 'dribble') timeline.push({t: s.push - 0.32, m: 'jab', b: 0.12}, {t: s.push - 0.18, m: 'dribble', b: 0.16}, {t: s.catch + 0.06, m: 'gather', b: 0.25});
    if (s.k === 'pass' && s.style === 'handoff') timeline.push({t: Math.max(s.t - 0.36, Math.max(-1, ...segs.filter((d): d is Extract<Seg, {k: 'dribbleRun'}> => d.k === 'dribbleRun' && d.t1 <= s.t).map((d) => d.t1)) + 0.1), m: 'handoff', b: 0.26}, {t: (s.t1 ?? s.t + 0.2) + 0.32, m: 'screen', b: 0.35});
    else if (s.k === 'pass') timeline.push({t: s.t - 0.3, m: 'pocket', b: 0.15}, {t: s.t - 0.14, m: 'pass', b: 0.1}, {t: s.t + 0.45, m: 'ready', b: 0.4});
    // opt-in (2026-12-03, FBCV Reel V3): play.v33shotRecover = 'relaxed' -> after the landing the shooter's arms come down
    // to his sides (default 'ready' held both hands out in front at chest height for the rest of the play)
    const rec = ((play as Play & {v33shotRecover?: string}).v33shotRecover ?? 'ready') as ArmKey32['m'];
    const recB = rec === 'ready' ? 0.45 : 0.6;
    if (s.k === 'jumpshot' && shot) timeline.push({t: shot.armT ?? shot.gatherT, m: 'jumpshot', b: 0.2}, {t: shot.recoverT, m: rec, b: recB});
    if (s.k === 'layup' && shot) timeline.push({t: shot.armT ?? shot.gatherT, m: 'layup', b: 0.12}, {t: shot.recoverT, m: rec, b: recB});
    if (s.k === 'burst') timeline.push({t: s.t - 0.05, m: 'run', b: 0.12});
    if (s.k === 'rebound' && shot?.reb) timeline.push({t: shot.armT ?? shot.gatherT, m: 'rebound', b: 0.25}, ...(shot.reb.ball ? [] : [{t: shot.recoverT, m: 'hands' as const, b: 0.45}]));
  }
  timeline.sort((a, b) => a.t - b.t);
  // opt-in (2026-12-09, E2A Learn 001 V2, owner review "moves with the ball without dribbling"): play.dribbleGuard.
  // A live dribble owns the arms. Without it, a catch's 'pocket' key (+0.42 s) that falls AFTER the start of a dribble
  // that begins < 0.5 s after the catch (catch, short look / fake, drive) kept the ball in the chest pocket for the whole
  // dribble: the handler ran with the ball in his hands (travel) while the bounce schedule existed. Same for a pass's
  // 'pocket' key (-0.3 s) that fell inside the dribble, and a 'gather' key at the dribble end that came AFTER the pass
  // key (the gather overrode the pass motion). Rules: (1) a 'pocket' key inside [t0 - 0.12, t1) of a dribble moves to
  // t0 - 0.15 when that is still >= 0.12 s after its catch, else it is dropped (give -> dribble); (2) a pass key within
  // 0.4 s before the dribble end pulls the 'gather' key to 0.12 s before the pass key.
  if ((play as Play & {dribbleGuard?: boolean}).dribbleGuard) {
    const runs = segs.filter((d): d is Extract<Seg, {k: 'dribbleRun'}> => d.k === 'dribbleRun');
    const catchTs = segs.filter((c) => c.k === 'catch').map((c) => (c as Extract<Seg, {k: 'catch'}>).t);
    for (const d of runs) {
      for (let i = timeline.length - 1; i >= 0; i--) {
        const k = timeline[i];
        if (k.m !== 'pocket' || k.t < d.t0 - 0.12 || k.t >= d.t1) continue;
        const ct = Math.max(-9, ...catchTs.filter((c) => c <= k.t));
        const nt = d.t0 - 0.15;
        if (k.t < d.t0 && nt - ct >= 0.12) k.t = nt;
        else if (nt - ct >= 0.12) k.t = nt;
        else timeline.splice(i, 1);
      }
      // (3) 2026-12-09 (E2A Learn 004-012 review): a catch straight into a dribble (dribble starts AT the catch) put the
      // catch's 'give' key at the same time as the 'dribble' key; the sort kept 'give' last, so the receiver ran the
      // whole dribble with the ball in his hands (renders as a travel, no bounce). The dribble key now follows the give.
      const dk = timeline.find((k) => k.m === 'dribble' && Math.abs(k.t - d.t0) < 1e-6);
      const gv = timeline.find((k) => k.m === 'give' && k.t >= d.t0 - 0.02 && k.t < d.t0 + 0.3);
      if (dk && gv && dk.t <= gv.t + 0.06) dk.t = gv.t + 0.08;
      const pk = timeline.find((k) => k.m === 'pass' && k.t > d.t1 - 0.4 && k.t <= d.t1 + 0.02);
      const gk = timeline.find((k) => k.m === 'gather' && Math.abs(k.t - d.t1) < 1e-6);
      if (pk && gk) gk.t = Math.max(d.t0 + 0.2, pk.t - 0.12);
    }
    timeline.sort((a, b) => a.t - b.t);
  }
  // opt-in (2026-12-09, E2AL-020 Attacking Closeouts): play.shotFake = true + a {type: 'fake', from, to} action on the
  // holder -> shot fake: the ball rises to the shooting set point ('set', the jump-shot pocket at the forehead) and comes
  // back to triple threat. No jump, no release; the feet keep the stance. Plays without the flag are unchanged.
  const fakeOn = !!(play as Play & {shotFake?: boolean}).shotFake;
  if (fakeOn) {
    const acts = ((play as unknown as {actions?: Record<string, {type: string; from: number; to: number}[]>}).actions?.[id] ?? []).filter((a) => a.type === 'fake');
    for (const f of acts) timeline.push({t: f.from, m: 'set' as ArmKey32['m'], b: 0.16}, {t: f.to, m: 'triple', b: 0.2});
    if (acts.length) timeline.sort((a, b) => a.t - b.t);
  }
  // ball windows own the arms: between the catch (or the start, for a player who has the ball) and the release only
  // ball modes are taken, and inside the jump-shot cycle only the jump shot (a stand 'ready' key at 7.4 s took the
  // ball out of the hands mid-shot: QC palm gap 0.8 m at the release)
  // V3.3: every possession window (catch -> release, or start -> release); inside a window only ball modes are taken
  const BALL = ['reach', 'take', 'give', 'pocket', 'triple', 'jab', 'dribble', 'gather', 'jumpshot', 'pass', 'handoff', 'layup', 'rebound', 'chin', ...(fakeOn ? ['set'] : [])];
  const wins = windowsOf(segs, shot);
  for (const k of timeline) {
    if (shot && k.t > (shot.armT ?? shot.gatherT) + 1e-6 && k.t < shot.recoverT - 1e-6) continue;
    if (wins.some((w) => k.t > w.a - (w.start === 'catch' ? 0.45 : w.start === 'handoff' ? 0.42 : 0) + 1e-6 && k.t < w.b - 1e-6) && !BALL.includes(k.m as string)) continue;
    arms.push({t: Math.max(0, k.t), m: k.m, b: k.b});
  }
  // a player holding the ball at t = 0 starts in a ball mode (triple threat / dribble), not 'ready'
  if (wins.some((w) => w.start === 'start') && arms.length && !BALL.includes(arms[0].m as string)) arms[0] = {...arms[0], m: of('dribbleRun').some((d) => d.t0 < 0.05) ? 'dribble' : 'triple'};
  // ---------------------------------------------------------------- look
  const look: Clip31['look'] = [{t: 0, at: 'path'}];
  for (const s of segs) {
    if (s.k === 'stand') look.push({t: s.t0, at: typeof s.face === 'string' && s.face !== 'path' ? s.face : 'path', b: 0.3});
    if (s.k === 'move') look.push({t: s.t0, at: s.mode === 'shuffle' || s.mode === 'backpedal' || s.mode === 'closeout' ? (typeof s.face === 'string' ? s.face : 'rim') : 'path', b: 0.3});
    if (s.k === 'plant' && s.cut) look.push({t: s.t - 0.25, at: 'ahead', b: 0.2});
    if (s.k === 'catch') look.push({t: s.t - 1.2, at: s.from ?? 'ball', b: 0.3}, {t: s.t - 0.35, at: 'ball', b: 0.2}, {t: s.t + 0.25, at: 'rim', b: 0.4});
    if (s.k === 'pass') look.push({t: s.t - 0.6, at: s.to, b: 0.25});
    if (s.k === 'jumpshot' && shot) look.push({t: shot.armT ?? shot.gatherT, at: 'rim', b: 0.25}, {t: shot.release + 0.1, at: 'ball', b: 0.3}, {t: shot.t1 + 0.4, at: 'rim', b: 0.4});
    if (s.k === 'layup' && shot) look.push({t: shot.gatherT + 0.05, at: 'rim', b: 0.15}, {t: shot.t1 + 0.35, at: 'ball', b: 0.35});
    if (s.k === 'look') look.push({t: s.t, at: s.at, b: s.b ?? 0.2});
    if (s.k === 'rebound' && shot?.reb) look.push({t: (shot.armT ?? shot.gatherT) - 0.1, at: 'ball', b: 0.25});
  }
  look.sort((a, b) => a.t - b.t);
  // ---------------------------------------------------------------- ball
  const dr = of('dribble')[0];
  const ct = catches[0];
  const ps = of('pass')[0];
  const passes = of('pass').map((p) => ({t: p.t, to: p.to, style: p.style ?? 'chest', t1: p.t1}));
  const ball: Clip31['ball'] = {
    catchT: ct?.t,
    releaseT: shot?.release ?? ps?.t,
    dribble: dr ? {push: dr.push, floor: dr.floor, catch: dr.catch} : undefined,
  };
  // E2A Leg Fix (opt-in play.v33legs): PIVOT GUARANTEE. A foot that stays planted while the body turns pivots on its
  // ball (0.2 s) as soon as the hips have turned more than 60 deg away from it, back to within 20 deg: before, a
  // planted foot could end up pointing backward (178 deg from the pelvis, a twisted knee) while a ball handler or a
  // defender turned slowly on the spot between two steps.
  const autoPivots: {s: 0 | 1; t0: number; t1: number; dyaw: number}[] = [];
  if (STRIDE) {
    const inJ = (t: number) => !!shot && t > shot.t0 - 0.35 && t < shot.t1 + 0.1;
    for (const s of [0, 1] as const) {
      const fs = steps.filter((x) => x.s === s).sort((a, b) => a.land - b.land);
      const ivs: [number, number, number][] = [[0, fs.length ? fs[0].lift : c.dur, hAt(0)]];
      fs.forEach((x, i) => ivs.push([x.land, i + 1 < fs.length ? fs[i + 1].lift : c.dur, hAt(x.land) + (x.yaw ?? 0)]));
      for (const [a, b, y0] of ivs) {
        let y = y0;
        for (let t = a + 0.1; t < b - 0.22; t += 0.05) {
          if (inJ(t)) continue;
          const d = wrap(hAt(t + 0.1) - y);
          if (Math.abs(d) <= 1.05) continue;
          const dy = d - Math.sign(d) * 0.35;
          autoPivots.push({s, t0: r3x(t), t1: r3x(t + 0.2), dyaw: r3x(dy)});
          y += dy;
          t += 0.2;
        }
      }
    }
  }
  return {
    label, heading, chest, lean, roll, pelvisRoll, drop, ...(STRIDE ? {legs: true} : {}),
    init: [{f: 0.04, l: -0.17 - 0.5 * K.width}, {f: -0.08, l: 0.19 + 0.5 * K.width}],
    steps, pivots: STRIDE ? [...of('pivot').map((p) => ({s: p.side, t0: p.t0, t1: p.t1, dyaw: p.dyaw})), ...autoPivots].sort((a, b) => a.t0 - b.t0) : of('pivot').map((p) => ({s: p.side, t0: p.t0, t1: p.t1, dyaw: p.dyaw})),
    jump: shot ? {t0: shot.t0, t1: shot.t1, H: shot.H} : undefined,
    look, arms, ball, shot, pass: ps ? {t: ps.t, to: ps.to} : undefined,
    stanceW, vary: {...V, profile: PF, k: K}, script, facing: heading,
    windows: wins, passes,
    // single bounces of a script ('dribble' push / floor / catch) run on the SAME live-dribble model with their exact times
    dribbles: [...of('dribbleRun').map((d) => ({t0: d.t0, t1: d.t1, hand: d.hand ?? 1, floors: d.floors, ...(d.cross?.length ? {cross: d.cross} : {})})),
      ...of('dribble').map((d) => ({t0: d.push - 0.18, t1: d.catch + 0.3, hand: 1 as const, floors: [d.floor], push: [d.push], catch: [d.catch]}))].sort((a, b) => a.t0 - b.t0),
    catches: catches.map((x) => ({t: x.t, from: x.from, style: x.style ?? 'chest'})),
    stances: of('stand').map((x) => ({t0: x.t0, t1: x.t1, pose: x.pose})), profile: PF,
  };
};

export type {V3};
