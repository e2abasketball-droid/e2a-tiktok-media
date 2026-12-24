// E2A INNOVATION LAB (2026-12-20) - Project 03 VISUAL INTELLIGENCE 2.0: pure analytics layer (no React, no three.js).
//
// Every number here is computed from the canonical sampler `sample(play, t)` (positions, velocities, ball holder /
// flight) plus the simulated body heading of the rig (`bodyRowAt(...).heading`, the heading the validators check).
// Nothing is hand-placed. The same functions feed the 3D layer (VI3D.tsx), the tests (analytics.test.mts) and any
// validator. All thresholds are named constants (coaching heuristics, REVIEW_REQUIRED by a coach, not league rules).
//
// HONESTY RULES baked into the names:
//   - "attention" is BODY ORIENTATION (rig heading), never gaze or eye tracking.
//   - "shot window" is GEOMETRIC (nearest defender distance + closing speed), never a make probability.
//   - "interceptable" is a kinematic reach estimate (reaction + acceleration + top speed), not a turnover prediction.
//
// Coordinates: engine metres, x -7.5..7.5, y = 0 at the endline, rim at FIBA.basket = (0, 1.575).
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {Frame} from '../../tactical/play.ts';
import {FIBA} from '../../tactical/geometry.ts';
import {bodyRowAt} from '../../t3d/rig.ts';
import type {PlayWithActions} from '../../t3d/rig.ts';

export type V2 = [number, number];
export const RIM: V2 = [FIBA.basket[0], FIBA.basket[1]];

// ---------------------------------------------------------------- thresholds (named, documented in the README)
export const TH = {
  passSpeed: 8.5,        // m/s average ball speed of a chest/skip pass (for ball arrival time along the lane)
  defReact: 0.25,        // s reaction before a STILL defender starts moving (0 if already closing > 1 m/s)
  defAccel: 6.0,         // m/s^2 defender acceleration
  defVmax: 6.5,          // m/s defender top speed (closeout sprint)
  defReach: 0.9,         // m arm + lunge: a defender this close to the ball path can touch the ball
  laneSkipStart: 0.12,   // lane fraction ignored at the passer end (on-ball pressure is not a lane blocker)
  laneSkipEnd: 0.9,      // beyond this fraction we are at the catch: handled as "denied" instead
  laneClosed: 0.7,       // m defender already this close to the lane = CLOSED
  laneThreat: 1.6,       // m defender within this distance (but not able to get there in time) = THREATENED
  blockZ: 2.7,           // m highest ball a defender can get a hand on (standing jump); an overhead arc above it passes
  denyM: 0.8,            // m receiver's nearest defender this close AND on the passer side = catch denied (THREATENED)
  actualLead: 0.6,       // s before a pass release when the lane is marked as the ACTUAL pass
  attnCone: 75,          // deg half-angle of the body-orientation cone (150 deg total) used for "ball/man in front"
  openSep: 2.0,          // m nearest defender beyond this = separated / open attacker
  numbersR: 5.0,         // m radius around the ball for ball-zone numbers
  lateM: 1.8,            // m ball holder's nearest / assigned defender farther than this once he has the ball = LATE
  helpLine: 1.6,         // m defender within this of the holder->rim segment = on the help line
  helpManFar: 3.0,       // m helper's own man at least this far away = COMMITTED help
  longRecovery: 0.9,     // s estimated recovery time above this = LONG RECOVERY
  recoverV: 5.5,         // m/s recovery run speed for the estimate
  contestM: 1.0,         // m distance at which a closeout/shot is contested
  shotOpen: 1.8,         // m nearest defender at least this far ...
  shotOpenAfter: 1.2,    // ... and still at least this far after closing for `shotLook` s = OPEN window
  shotTight: 1.0,        // m below this (now or after closing) = CONTESTED, between = TIGHT
  shotLook: 0.5,         // s typical catch -> release time used for the closing projection
  tooClose: 2.8,         // m two attackers closer than this crowd each other (spacing)
  driveOpen: 1.2,        // m clearance of a driving lane to be OPEN
  driveAngle: 25,        // deg left/right driving lanes either side of the rim line
  lowManRim: 4.8,        // m low man must be within this of the rim
  splitGap: 1.4,         // m split defender (inside the ball->two shooters wedge, in front of both) at least this far from each
  guessV: 1.5,           // m/s running at one of the two shooters while the ball is held = GUESS
  splitBalance: 0.55,    // nearer / farther shooter distance at least this (else he has picked one = GUESS)
  tagM: 1.7,             // m defender this close to a non-assigned roller/cutter in the paint area = TAG
  paintR: 4.2,           // m "paint area" radius around the rim for rollers / cutters
  closeoutV: 2.0,        // m/s closing speed toward a non-assigned shooter that makes it an X-OUT
  weakX: 1.0,            // m |x| beyond which an attacker is on a side (else middle)
};

// ---------------------------------------------------------------- small geometry
export const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const sub = (a: V2, b: V2): V2 => [a[0] - b[0], a[1] - b[1]];
const norm = (v: V2): V2 => { const L = Math.hypot(v[0], v[1]) || 1; return [v[0] / L, v[1] / L]; };
const dot = (a: V2, b: V2) => a[0] * b[0] + a[1] * b[1];
export const segDist = (p: V2, a: V2, b: V2): {d: number; u: number; c: V2} => {
  const v = sub(b, a);
  const L2 = dot(v, v);
  const u = L2 < 1e-12 ? 0 : Math.max(0, Math.min(1, dot(sub(p, a), v) / L2));
  const c: V2 = [a[0] + u * v[0], a[1] + u * v[1]];
  return {d: dist(p, c), u, c};
};
const wrapDeg = (d: number) => { let x = d; while (x > 180) x -= 360; while (x < -180) x += 360; return x; };
const angTo = (from: V2, to: V2) => (Math.atan2(to[1] - from[1], to[0] - from[0]) * 180) / Math.PI;
const r2 = (x: number) => Math.round(x * 100) / 100;

/** distance a defender covers in `t` s starting at closing speed v0 (>= 0), accel defAccel, capped at defVmax */
export const reachIn = (t: number, v0: number) => {
  if (t <= 0) return 0;
  const v = Math.min(TH.defVmax, Math.max(0, v0));
  const tA = (TH.defVmax - v) / TH.defAccel;
  if (t <= tA) return v * t + 0.5 * TH.defAccel * t * t;
  return v * tA + 0.5 * TH.defAccel * tA * tA + TH.defVmax * (t - tA);
};
/** time to cover distance s starting at closing speed v0 (inverse of reachIn) */
export const timeFor = (s: number, v0: number) => {
  if (s <= 0) return 0;
  let lo = 0, hi = 10;
  for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (reachIn(m, v0) >= s) hi = m; else lo = m; }
  return hi;
};

// ---------------------------------------------------------------- the analysed frame
export type VIState = {
  t: number;
  pos: Record<string, V2>;
  vel: Record<string, V2>;
  heading: Record<string, number>;   // radians, 0 = +x (rig body yaw); falls back to the sampler facing
  off: string[];
  def: string[];
  holder?: string;
  ball: [number, number, number];
  inFlight?: 'pass' | 'shot' | 'layup';
  matchups: Record<string, string>;  // defender -> attacker (play spec `guards`, else greedy nearest at t = 0)
  ballSide: number;                  // sign of the ball x (-1 left, +1 right, 0 middle)
};

const matchCache = new WeakMap<Play, Record<string, string>>();
export const matchupsOf = (play: Play): Record<string, string> => {
  const hit = matchCache.get(play);
  if (hit) return hit;
  const out: Record<string, string> = {};
  play.players.filter((p) => p.team === 'X' && p.guards).forEach((p) => (out[p.id] = p.guards!));
  const D = play.players.filter((p) => p.team === 'X' && !out[p.id]).map((p) => p.id);
  const taken = new Set(Object.values(out));
  const O = play.players.filter((p) => p.team === 'O' && !taken.has(p.id)).map((p) => p.id);
  if (D.length && O.length) {
    const f0 = sample(play, 0);
    const pairs = D.flatMap((d) => O.map((o) => [dist(f0.players[d].pos as V2, f0.players[o].pos as V2), d, o] as [number, string, string])).sort((a, b) => a[0] - b[0]);
    const ud = new Set<string>(), uo = new Set<string>();
    for (const [, d, o] of pairs) if (!ud.has(d) && !uo.has(o)) { out[d] = o; ud.add(d); uo.add(o); }
  }
  matchCache.set(play, out);
  return out;
};

export type HeadingFn = (play: Play, id: string, t: number, f: Frame) => number;
/** rig body heading (what tools/iq_play_validate.py checks); falls back to the sampler facing */
export const rigHeading: HeadingFn = (play, id, t, f) => {
  try {
    const r = bodyRowAt(play as unknown as PlayWithActions, id, t) as {heading?: number} | undefined;
    if (r && Number.isFinite(r.heading)) return r.heading as number;
  } catch { /* plays without rig data: fall back */ }
  return f.players[id].facing;
};

export const viState = (play: Play, t: number, headingFn: HeadingFn = rigHeading): VIState => {
  const f = sample(play, t);
  const pos: Record<string, V2> = {}, vel: Record<string, V2> = {}, heading: Record<string, number> = {};
  const off: string[] = [], def: string[] = [];
  for (const p of play.players) {
    const s = f.players[p.id];
    pos[p.id] = [s.pos[0], s.pos[1]];
    vel[p.id] = [s.vel[0], s.vel[1]];
    heading[p.id] = headingFn(play, p.id, f.t, f);
    (p.team === 'O' ? off : def).push(p.id);
  }
  const b = f.ball.pos;
  return {t: f.t, pos, vel, heading, off, def, holder: f.ball.holder, ball: [b[0], b[1], b[2]], inFlight: f.ball.inFlight,
    matchups: matchupsOf(play), ballSide: Math.abs(b[0]) < TH.weakX ? 0 : Math.sign(b[0])};
};

/** closing speed of player `a` toward point `p` (m/s, positive = getting closer) */
export const closingSpeed = (s: VIState, a: string, p: V2) => {
  const d = sub(p, s.pos[a]);
  const L = Math.hypot(d[0], d[1]);
  return L < 1e-6 ? 0 : dot(s.vel[a], [d[0] / L, d[1] / L]);
};
const nearestDef = (s: VIState, p: V2, exclude: string[] = []) => {
  let best = {id: '', d: Infinity};
  for (const d of s.def) if (!exclude.includes(d)) { const dd = dist(s.pos[d], p); if (dd < best.d) best = {id: d, d: dd}; }
  return best;
};
const guardOf = (s: VIState, att: string) => Object.keys(s.matchups).find((d) => s.matchups[d] === att);

// ---------------------------------------------------------------- ball events: actual passes
export type PassEv = {from: string; to: string; t0: number; t1: number};
export const passesOf = (play: Play): PassEv[] =>
  play.ball.filter((b) => b.type === 'pass').map((b) => ({from: (b as PassEv).from, to: (b as PassEv).to, t0: (b as PassEv).t0, t1: (b as PassEv).t1}));
/** the pass that is about to be released (within actualLead s) or is in flight at t */
export const actualPassAt = (play: Play, t: number): PassEv | undefined =>
  passesOf(play).find((p) => t >= p.t0 - TH.actualLead && t <= p.t1);
const nextRelease = (play: Play, id: string, t: number) => {
  let best = Infinity;
  for (const b of play.ball) {
    const who = (b as {from?: string; player?: string}).from ?? (b as {player?: string}).player;
    const t0 = (b as {t0?: number}).t0;
    if (b.type !== 'hold' && who === id && t0 !== undefined && t0 >= t - 1e-6) best = Math.min(best, t0);
  }
  return best;
};

// ---------------------------------------------------------------- 1. passing lanes (+ actual vs potential)
export type LaneStatus = 'available' | 'threatened' | 'interceptable' | 'closed';
export type Lane = {passer: string; receiver: string; length: number; status: LaneStatus; by?: string; clearance: number;
  interceptAt?: V2; actual: boolean};
export const passingLanes = (play: Play, s: VIState): Lane[] => {
  const act = actualPassAt(play, s.t);
  const passer = s.holder ?? (act && s.inFlight === 'pass' ? act.from : undefined);
  if (!passer) return [];
  const a = s.pos[passer];
  const out: Lane[] = [];
  for (const r of s.off) {
    if (r === passer) continue;
    const b = s.pos[r];
    const L = dist(a, b);
    let status: LaneStatus = 'available', by: string | undefined, clearance = Infinity, interceptAt: V2 | undefined;
    const rank = {available: 0, threatened: 1, interceptable: 2, closed: 3} as const;
    // ball model: potential passes = chest pass at passSpeed (flat ~1.3 m); the ACTUAL pass uses its real timing and,
    // for an overhead pass, its arc (a defender under the arc cannot reach it)
    const isAct = !!act && act.from === passer && act.to === r;
    const ev = isAct ? (play.ball.find((e) => e.type === 'pass' && (e as PassEv).t0 === act!.t0) as {style?: string; arc?: number} | undefined) : undefined;
    const speed = isAct ? Math.max(3, L / Math.max(0.2, act!.t1 - act!.t0)) : TH.passSpeed;
    const zAt = (u: number) => ev?.style === 'overhead' ? 2.2 + 4 * u * (1 - u) * ((ev.arc ?? 2.4) - 2.2) : 1.3;
    for (const d of s.def) {
      const {d: dd, u, c} = segDist(s.pos[d], a, b);
      if (u > TH.laneSkipStart && u < TH.laneSkipEnd && zAt(u) <= TH.blockZ) {
        if (dd < clearance) { clearance = dd; if (status === 'available') by = d; }
        let st: LaneStatus = 'available';
        if (dd < TH.laneClosed) st = 'closed';
        else {
          const vc = closingSpeed(s, d, c);
          const tb = (u * L) / speed;
          const tau = tb - (vc > 1 ? 0 : TH.defReact);
          if (reachIn(tau, vc) >= dd - TH.defReach) st = 'interceptable';
          else if (dd < TH.laneThreat) st = 'threatened';
        }
        if (rank[st] > rank[status]) { status = st; by = d; interceptAt = st === 'interceptable' ? c : undefined; }
      } else if (u >= TH.laneSkipEnd && dd < TH.denyM && dist(s.pos[d], b) < 1.2) {
        // receiver's defender sitting in the passing lane at the catch: catch denied
        if (rank.threatened > rank[status]) { status = 'threatened'; by = d; }
      }
    }
    out.push({passer, receiver: r, length: r2(L), status, by, clearance: r2(clearance === Infinity ? 99 : clearance), interceptAt, actual: isAct});
  }
  return out.sort((x, y) => y.clearance - x.clearance);
};

// ---------------------------------------------------------------- 2. defensive attention (BODY ORIENTATION only)
export type AttnLabel = 'ball-and-man' | 'ball-only' | 'man-only' | 'neither';
export type Attention = {defender: string; man: string; heading: number; toBall: number; toMan: number; label: AttnLabel;
  basis: 'body orientation (rig heading), not gaze'};
/** ball / man inside the +-attnCone body-orientation cone. On-ball defenders: man = ball, so 'ball-and-man' when facing it. */
export const attention = (s: VIState): Attention[] => s.def.map((d) => {
  const man = s.matchups[d];
  const h = (s.heading[d] * 180) / Math.PI;
  const ballP: V2 = s.holder ? s.pos[s.holder] : [s.ball[0], s.ball[1]];
  const toBall = Math.abs(wrapDeg(angTo(s.pos[d], ballP) - h));
  const toMan = man ? Math.abs(wrapDeg(angTo(s.pos[d], s.pos[man]) - h)) : 180;
  const b = toBall <= TH.attnCone, m = toMan <= TH.attnCone;
  const label: AttnLabel = b && m ? 'ball-and-man' : b ? 'ball-only' : m ? 'man-only' : 'neither';
  return {defender: d, man, heading: s.heading[d], toBall: r2(toBall), toMan: r2(toMan), label, basis: 'body orientation (rig heading), not gaze'};
});

// ---------------------------------------------------------------- 3. defensive rotation roles
export type Role = 'guess' | 'on-ball' | 'low-man' | 'help' | 'tag' | 'split' | 'last-man' | 'help-the-helper' | 'x-out' | 'recover';
export type RoleRow = {defender: string; roles: Role[]; primary?: Role; why: string};
export const rotationRoles = (play: Play, s: VIState): RoleRow[] => {
  const ballP: V2 = [s.ball[0], s.ball[1]];
  const holder = s.holder;
  const hp = holder ? s.pos[holder] : ballP;
  const rows: Record<string, RoleRow> = Object.fromEntries(s.def.map((d) => [d, {defender: d, roles: [] as Role[], why: ''}]));
  const add = (d: string, r: Role, why: string) => { rows[d].roles.push(r); rows[d].why += (rows[d].why ? '; ' : '') + why; };
  const manOf = (d: string) => s.matchups[d];
  // side of the court the ball is on: an attacker is weak side when on the opposite side (|x| > weakX)
  const side = holder ? (Math.abs(hp[0]) < TH.weakX ? 0 : Math.sign(hp[0])) : s.ballSide;
  const weakAtt = (o: string) => side !== 0 && Math.sign(s.pos[o][0]) === -side && Math.abs(s.pos[o][0]) > TH.weakX;
  // on-ball
  const ob = holder ? nearestDef(s, hp) : {id: '', d: Infinity};
  const onBall = ob.d < 2.5 ? ob.id : undefined;
  if (onBall) add(onBall, 'on-ball', `nearest to ${holder} (${r2(ob.d)} m)`);
  // help: on the holder -> rim line (or close to the holder) while the own man is far
  const helpers: string[] = [];
  if (holder) for (const d of s.def) {
    if (d === onBall) continue;
    const {d: dl, u} = segDist(s.pos[d], hp, RIM);
    const man = manOf(d);
    const manFar = man ? dist(s.pos[d], s.pos[man]) : 9;
    const backToMan = man ? closingSpeed(s, d, s.pos[man]) > 1.5 : false;
    if (((dl < TH.helpLine && u > 0.2) || dist(s.pos[d], hp) < 2.0) && manFar > TH.helpManFar && man !== holder && !backToMan) {
      helpers.push(d);
      add(d, 'help', `${r2(dl)} m from the ${holder}->rim line, own man ${man} ${r2(manFar)} m away`);
    }
  }
  // tag: close to a NON-assigned roller / cutter in the paint area
  for (const d of s.def) {
    if (d === onBall) continue;
    for (const o of s.off) {
      if (o === manOf(d) || o === holder) continue;
      const inPaint = dist(s.pos[o], RIM) < TH.paintR;
      const toRim = closingSpeed(s, o, RIM);
      if (inPaint && dist(s.pos[d], s.pos[o]) < TH.tagM && (toRim > 0.3 || dist(s.pos[o], RIM) < 3.5) && dist(s.pos[d], s.pos[manOf(d) ?? o]) > 2.0) {
        if (!helpers.includes(d)) helpers.push(d);
        add(d, 'tag', `bumps ${o} (not his man) ${r2(dist(s.pos[d], s.pos[o]))} m, ${o} in the paint`);
        break;
      }
    }
  }
  // low man: the weak-side defender (by his man) nearest the rim, inside lowManRim
  let lowMan: string | undefined;
  {
    const c = s.def.filter((d) => d !== onBall && manOf(d) && weakAtt(manOf(d)) && dist(s.pos[d], RIM) < TH.lowManRim)
      .sort((p, q) => dist(s.pos[p], RIM) - dist(s.pos[q], RIM));
    if (c.length) { lowMan = c[0]; add(lowMan, 'low-man', `weak-side defender nearest the rim (${r2(dist(s.pos[lowMan], RIM))} m)`); }
  }
  // split / last man: the other weak-side defender, between his man and the helper's man (two shooters, one defender)
  const helperMen = helpers.map(manOf).filter((m): m is string => !!m && weakAtt(m));
  const weakDefs = s.def.filter((d) => d !== onBall && d !== lowMan && !helpers.includes(d) && manOf(d) && weakAtt(manOf(d)));
  if (weakDefs.length) {
    const last = weakDefs.slice().sort((p, q) => dist(s.pos[q], hp) - dist(s.pos[p], hp))[0];
    if (helpers.length) add(last, 'last-man', `weak-side defender farthest from the ball while ${helpers.join('/')} help`);
  }
  for (const d of weakDefs) {
    const mine = manOf(d);
    for (const hm of helperMen) {
      if (hm === mine) continue;
      // inside the wedge ball -> (his man, helper's man), clearly in front of both, not glued to either
      const aA = angTo(hp, s.pos[mine]), aB = angTo(hp, s.pos[hm]), aD = angTo(hp, s.pos[d]);
      const span = Math.abs(wrapDeg(aA - aB));
      const inWedge = Math.abs(wrapDeg(aD - aA)) <= span + 4 && Math.abs(wrapDeg(aD - aB)) <= span + 4;
      const g1 = dist(s.pos[d], s.pos[mine]), g2 = dist(s.pos[d], s.pos[hm]);
      const inFront = dist(hp, s.pos[d]) < 0.9 * Math.min(dist(hp, s.pos[mine]), dist(hp, s.pos[hm]));
      const balance = Math.min(g1, g2) / Math.max(g1, g2);
      // commitment by MOVEMENT while the ball is still held: running at one shooter and away from the other
      const vA = closingSpeed(s, d, s.pos[mine]), vB = closingSpeed(s, d, s.pos[hm]);
      const moving = holder && vB > TH.guessV && vA < 0.2 && g2 < g1;   // running at the helper's man and already nearer him
      const placed = balance < TH.splitBalance && Math.min(g1, g2) < 2.2;
      const nearIsHelpersMan = (moving ? vB > vA : g2 < g1);
      if (holder && (moving || placed) && nearIsHelpersMan) {
        // he abandons his own man to jump the helper's man before the pass (staying home on his own man is not a guess)
        const near = hm, far = mine;
        add(d, 'guess', `commits to ${near} while the ball is held (${moving ? `${r2(Math.max(vA, vB))} m/s at him` : `${r2(Math.min(g1, g2))} m from him`}), ${far} left open`);
      } else if (inWedge && inFront && g1 > TH.splitGap && g2 > TH.splitGap && balance >= TH.splitBalance)
        add(d, 'split', `between ${mine} and ${hm} as seen from the ball (${r2(g1)} / ${r2(g2)} m)`);
    }
  }
  // help the helper: a non-original defender moving onto a helper's man
  for (const h of helpers) {
    const hm = manOf(h);
    if (!hm) continue;
    for (const d of s.def) {
      if (d === h || d === onBall || manOf(d) === hm || rows[d].roles.includes('split') || helpers.includes(d)) continue;
      const vc = closingSpeed(s, d, s.pos[hm]);
      const dd = dist(s.pos[d], s.pos[hm]);
      if (dd < dist(s.pos[d], s.pos[manOf(d) ?? hm]) && (vc > 1.0 || dd < 2.5)) add(d, 'help-the-helper', `covers ${hm}, the man ${h} left (${r2(dd)} m)`);
    }
  }
  // x-out / recover around a pass: who closes on the receiver, and is it his own man?
  const act = actualPassAt(play, s.t);
  const target = s.inFlight === 'pass' && act ? act.to : undefined;
  if (target) {
    for (const d of s.def) {
      const vc = closingSpeed(s, d, s.pos[target]);
      const sp = Math.hypot(s.vel[d][0], s.vel[d][1]);
      const g = guardOf(s, target);
      // heading AT the receiver (velocity within ~25 deg of him) and not farther than his own guard
      if (vc > TH.closeoutV && sp > 1e-6 && vc / sp > 0.9 && dist(s.pos[d], s.pos[target]) < 7 && (!g || dist(s.pos[d], s.pos[target]) <= dist(s.pos[g], s.pos[target]) + 0.5)) {
        if (manOf(d) !== target) add(d, 'x-out', `sprints at ${target} (not his man) ${r2(vc)} m/s`);
      }
    }
  }
  for (const d of s.def) {
    const man = manOf(d);
    if (!man || rows[d].roles.length) continue;
    const vc = closingSpeed(s, d, s.pos[man]);
    if (vc > 1.5 && dist(s.pos[d], s.pos[man]) > 2.0) add(d, 'recover', `running back to ${man} (${r2(vc)} m/s)`);
  }
  const order: Role[] = ['guess', 'x-out', 'tag', 'low-man', 'split', 'help-the-helper', 'help', 'last-man', 'recover', 'on-ball'];
  return s.def.map((d) => { const r = rows[d]; r.primary = order.find((o) => r.roles.includes(o)); return r; });
};

// ---------------------------------------------------------------- 4. advantage detection
export type Advantage = {
  separation: {attacker: string; nearest: string; d: number; open: boolean}[];
  ballZone: {att: number; def: number; label: string; advantage: boolean};
  weakZone: {att: string[]; def: string[]; label: string; advantage: boolean};
  late: {defender: string; attacker: string; d: number}[];
  committedHelp: {defender: string; leftMan: string; manD: number}[];
  longRecovery: {defender: string; attacker: string; d: number; tRecover: number}[];
};
export const advantages = (play: Play, s: VIState, roles = rotationRoles(play, s)): Advantage => {
  const ballP: V2 = [s.ball[0], s.ball[1]];
  const separation = s.off.map((o) => { const n = nearestDef(s, s.pos[o]); return {attacker: o, nearest: n.id, d: r2(n.d), open: n.d > TH.openSep}; });
  const na = s.off.filter((o) => dist(s.pos[o], ballP) < TH.numbersR).length;
  const nd = s.def.filter((d) => dist(s.pos[d], ballP) < TH.numbersR).length;
  const helpers = roles.filter((r) => r.roles.some((x) => x === 'help' || x === 'tag' || x === 'on-ball')).map((r) => r.defender);
  const side = s.holder ? (Math.abs(s.pos[s.holder][0]) < TH.weakX ? 0 : Math.sign(s.pos[s.holder][0])) : s.ballSide;
  const weak = (p: V2) => side !== 0 && Math.sign(p[0]) === -side && Math.abs(p[0]) > TH.weakX;
  const wa = s.off.filter((o) => o !== s.holder && weak(s.pos[o]));
  // weak-side defenders still available = on that side and NOT committed to the ball (help / tag / on-ball)
  const wd = s.def.filter((d) => weak(s.pos[d]) && !helpers.includes(d));
  const late: Advantage['late'] = [];
  const act = actualPassAt(play, s.t);
  // late = the ball holder's defender still far once he HAS the ball (a closeout in flight is not late yet)
  const threats = [s.holder].filter((x): x is string => !!x);
  void act;
  for (const a of threats) {
    const g = guardOf(s, a);
    const n = nearestDef(s, s.pos[a]);
    const d = Math.min(g ? dist(s.pos[g], s.pos[a]) : Infinity, n.d);
    if (d > TH.lateM) late.push({defender: g && dist(s.pos[g], s.pos[a]) <= n.d + 1e-9 ? g : n.id, attacker: a, d: r2(d)});
  }
  const committedHelp = roles.filter((r) => r.roles.includes('help') || r.roles.includes('tag')).map((r) => {
    const m = s.matchups[r.defender];
    return {defender: r.defender, leftMan: m, manD: r2(m ? dist(s.pos[r.defender], s.pos[m]) : 0)};
  }).filter((c) => c.manD > TH.helpManFar);
  const longRecovery = s.def.filter((d) => s.matchups[d] && s.matchups[d] !== s.holder).map((d) => {
    const m = s.matchups[d];
    const dd = dist(s.pos[d], s.pos[m]);
    return {defender: d, attacker: m, d: r2(dd), tRecover: r2(TH.defReact + Math.max(0, dd - TH.contestM) / TH.recoverV)};
  }).filter((x) => x.tRecover > TH.longRecovery);
  return {
    separation,
    ballZone: {att: na, def: nd, label: `${na}v${nd}`, advantage: na > nd && na >= 2},
    weakZone: {att: wa, def: wd, label: `${wa.length}v${wd.length}`, advantage: wa.length > wd.length && wa.length >= 2},
    late, committedHelp, longRecovery,
  };
};

// ---------------------------------------------------------------- 5. closeout
export type Closeout = {defender: string; shooter: string; d: number; closing: number; spot: V2; path: [V2, V2];
  tContest: number; tRelease: number; late: boolean};
/** closeout of `defender` on `shooter` at s.t: straight recovery path to a contest spot contestM short of the shooter,
 *  time-to-contest from the kinematic model (reaction only if not already closing), late if it exceeds the time left
 *  before the shooter's next release (ball events) or, without one, the catch + shotLook seconds. */
export const closeout = (play: Play, s: VIState, defender: string, shooter: string, catchT?: number): Closeout => {
  const p = s.pos[defender], q = s.pos[shooter];
  const d = dist(p, q);
  const dir = norm(sub(p, q));
  const spot: V2 = [q[0] + dir[0] * TH.contestM, q[1] + dir[1] * TH.contestM];
  const vc = closingSpeed(s, defender, q);
  const tContest = (vc > 1 ? 0 : TH.defReact) + timeFor(Math.max(0, d - TH.contestM), Math.max(0, vc));
  const rel = nextRelease(play, shooter, s.t);
  const tRelease = Number.isFinite(rel) ? rel - s.t : Math.max(0, (catchT ?? s.t) - s.t) + TH.shotLook;
  return {defender, shooter, d: r2(d), closing: r2(vc), spot, path: [p, spot], tContest: r2(tContest), tRelease: r2(tRelease), late: tContest > tRelease + 1e-6};
};
/** automatic closeout: during a pass (and until the receiver's next release, max 1.2 s after the catch) the receiver's
 *  assigned defender (else the nearest at the catch) closes out on him */
export const autoCloseout = (play: Play, s: VIState): Closeout | undefined => {
  const ps = passesOf(play).find((p) => s.t >= p.t0 && s.t <= Math.min(p.t1 + 1.2, nextRelease(play, p.to, p.t1)));
  if (!ps) return undefined;
  // the receiver's assigned defender (play spec `guards`) closes out; without one, the nearest defender at the catch
  const catchS = viState(play, ps.t1, () => 0);
  const d = guardOf(catchS, ps.to) ?? nearestDef(catchS, catchS.pos[ps.to]).id;
  return d ? closeout(play, s, d, ps.to, ps.t1) : undefined;
};

// ---------------------------------------------------------------- 6. shot window (GEOMETRIC, not a probability)
export type ShotWindow = {shooter: string; nearest: string; d: number; closing: number; dAfter: number; tToContest: number;
  status: 'open' | 'tight' | 'contested'; basis: 'geometry: nearest defender distance + closing speed (not a make probability)'};
export const shotWindow = (s: VIState, shooter: string): ShotWindow => {
  const q = s.pos[shooter];
  const n = nearestDef(s, q);
  const vc = n.id ? closingSpeed(s, n.id, q) : 0;
  const dAfter = Math.max(0, n.d - reachIn(TH.shotLook - (vc > 1 ? 0 : TH.defReact), Math.max(0, vc)) * (vc > 0.3 ? 1 : 0));
  const status = n.d >= TH.shotOpen && dAfter >= TH.shotOpenAfter ? 'open' : n.d < TH.shotTight || dAfter < TH.shotTight * 0.7 ? 'contested' : 'tight';
  const tToContest = vc > 0.3 ? r2((vc > 1 ? 0 : TH.defReact) + timeFor(Math.max(0, n.d - TH.contestM), vc)) : 99;
  return {shooter, nearest: n.id, d: r2(n.d), closing: r2(vc), dAfter: r2(dAfter), tToContest, status,
    basis: 'geometry: nearest defender distance + closing speed (not a make probability)'};
};

// ---------------------------------------------------------------- 7. spacing
export type Zone = 'paint' | 'L corner' | 'R corner' | 'L wing' | 'R wing' | 'top' | 'L mid' | 'R mid' | 'backcourt';
export const zoneOf = (p: V2): Zone => {
  const [x, y] = p;
  const dr = dist(p, RIM);
  if (y > 14) return 'backcourt';
  if (Math.abs(x) <= FIBA.keyHalfW && y <= FIBA.ftY) return 'paint';
  const beyond = dr >= FIBA.threeR - 0.3 || Math.abs(x) >= FIBA.cornerX - 0.3;
  if (beyond) {
    if (y < 3.0) return x < 0 ? 'L corner' : 'R corner';
    if (Math.abs(x) < 2.2) return 'top';
    return x < 0 ? 'L wing' : 'R wing';
  }
  return x < 0 ? 'L mid' : 'R mid';
};
export type Spacing = {tooClose: {a: string; b: string; d: number}[]; occupancy: Record<string, string[]>;
  drivingLanes: {name: 'rim' | 'left' | 'right'; from: V2; to: V2; clearance: number; by?: string; open: boolean}[]};
export const spacing = (s: VIState): Spacing => {
  const tooClose: Spacing['tooClose'] = [];
  for (let i = 0; i < s.off.length; i++) for (let j = i + 1; j < s.off.length; j++) {
    const d = dist(s.pos[s.off[i]], s.pos[s.off[j]]);
    if (d < TH.tooClose) tooClose.push({a: s.off[i], b: s.off[j], d: r2(d)});
  }
  const occupancy: Record<string, string[]> = {};
  for (const o of s.off) (occupancy[zoneOf(s.pos[o])] ??= []).push(o);
  const drivingLanes: Spacing['drivingLanes'] = [];
  if (s.holder) {
    const hp = s.pos[s.holder];
    const L = Math.min(dist(hp, RIM), 6.0);
    const base = Math.atan2(RIM[1] - hp[1], RIM[0] - hp[0]);
    for (const [name, da] of [['rim', 0], ['left', TH.driveAngle], ['right', -TH.driveAngle]] as const) {
      // 'left'/'right' as seen by the driver facing the rim
      const a = base + (da * Math.PI) / 180;
      const to: V2 = name === 'rim' ? RIM : [hp[0] + Math.cos(a) * L, hp[1] + Math.sin(a) * L];
      let clearance = Infinity, by: string | undefined;
      for (const d of s.def) {
        const {d: dd, u} = segDist(s.pos[d], hp, to);
        if (u > 0.08 && dd < clearance) { clearance = dd; by = d; }
      }
      const tt: V2 = [Math.max(-7.4, Math.min(7.4, to[0])), Math.max(0.2, to[1])];
      drivingLanes.push({name, from: hp, to: tt, clearance: r2(clearance), by, open: clearance >= TH.driveOpen});
    }
  }
  return {tooClose, occupancy, drivingLanes};
};

// ---------------------------------------------------------------- full analysis of one instant
export type VIAnalysis = {t: number; s: VIState; lanes: Lane[]; attention: Attention[]; roles: RoleRow[]; adv: Advantage;
  closeout?: Closeout; shot?: ShotWindow; spacing: Spacing};
export const analyse = (play: Play, t: number, headingFn?: HeadingFn): VIAnalysis => {
  const s = viState(play, t, headingFn);
  const roles = rotationRoles(play, s);
  const act = actualPassAt(play, t);
  const shooter = s.holder ?? (s.inFlight === 'pass' && act ? act.to : undefined);
  return {t: s.t, s, lanes: passingLanes(play, s), attention: attention(s), roles, adv: advantages(play, s, roles),
    closeout: autoCloseout(play, s), shot: shooter ? shotWindow(s, shooter) : undefined, spacing: spacing(s)};
};

// ---------------------------------------------------------------- timeline + hysteresis (no per-frame flicker)
/** categorical Schmitt filter: a new value replaces the current one only after it has persisted for `dwell` s
 *  (`dwellOff` when the new value is null = switching OFF). Deterministic, no state outside the array. */
export const stableCat = <X>(raw: (X | null)[], hz: number, dwell = 0.2, dwellOff = 0.3, eq: (a: X | null, b: X | null) => boolean = (a, b) => a === b): (X | null)[] => {
  const out: (X | null)[] = new Array(raw.length);
  let cur: X | null = raw[0] ?? null, cand: X | null = cur, run = 0;
  for (let i = 0; i < raw.length; i++) {
    const v = raw[i] ?? null;
    if (eq(v, cur)) { run = 0; cand = cur; } else {
      if (eq(v, cand)) run++; else { cand = v; run = 1; }
      const need = Math.max(1, Math.round((v === null ? dwellOff : dwell) * hz));
      if (run >= need) { cur = v; run = 0; }
    }
    out[i] = cur;
  }
  return out;
};

export type VITimeline = {hz: number; n: number; ticks: VIAnalysis[];
  /** stable categorical tracks, keyed by entity (see keysOf) */
  tracks: Record<string, (string | null)[]>};

/** raw categorical value of every entity at one instant: the entity key -> state string (null = not shown) */
export const keysOf = (a: VIAnalysis): Record<string, string | null> => {
  const k: Record<string, string | null> = {};
  for (const l of a.lanes) k[`lane:${l.passer}>${l.receiver}`] = l.actual ? 'actual' : l.status;
  for (const at of a.attention) k[`attn:${at.defender}`] = at.label;
  for (const r of a.roles) k[`role:${r.defender}`] = r.primary ?? null;
  k['adv:ball'] = a.adv.ballZone.advantage ? a.adv.ballZone.label : null;
  k['adv:weak'] = a.adv.weakZone.advantage ? a.adv.weakZone.label : null;
  for (const l of a.adv.late) k[`late:${l.defender}`] = 'late';
  for (const c of a.adv.committedHelp) k[`committed:${c.defender}`] = 'committed';
  for (const c of a.adv.longRecovery) k[`longrec:${c.defender}`] = 'long';
  for (const sp of a.adv.separation) k[`sep:${sp.attacker}`] = sp.open ? 'open' : null;
  if (a.closeout) k[`closeout:${a.closeout.defender}>${a.closeout.shooter}`] = a.closeout.late ? 'late' : 'in-time';
  if (a.shot) k[`shot:${a.shot.shooter}`] = a.shot.status;
  for (const p of a.spacing.tooClose) k[`close:${p.a}-${p.b}`] = 'crowded';
  for (const d of a.spacing.drivingLanes) k[`drive:${d.name}`] = d.open ? 'open' : 'closed';
  return k;
};

const tlCache = new WeakMap<Play, Map<number, VITimeline>>();
/** analyses the whole play at `hz` once (memoised per play object) and applies hysteresis to every entity */
export const viTimeline = (play: Play, hz = 30, headingFn?: HeadingFn): VITimeline => {
  let m = tlCache.get(play);
  if (!m) { m = new Map(); tlCache.set(play, m); }
  const hit = headingFn ? undefined : m.get(hz);
  if (hit) return hit;
  const n = Math.floor(play.duration * hz) + 1;
  const ticks: VIAnalysis[] = [];
  for (let i = 0; i < n; i++) ticks.push(analyse(play, i / hz, headingFn));
  const raw = ticks.map(keysOf);
  const all = new Set<string>();
  raw.forEach((r) => Object.keys(r).forEach((k) => all.add(k)));
  const tracks: Record<string, (string | null)[]> = {};
  for (const k of all) tracks[k] = stableCat(raw.map((r) => r[k] ?? null), hz);
  const tl = {hz, n, ticks, tracks};
  if (!headingFn) m.set(hz, tl);
  return tl;
};

/** stable state of an entity at play time t, with fade (0..1) from the time since the state began / ended */
export const stateAt = (tl: VITimeline, key: string, t: number, fin = 0.25, fout = 0.3): {state: string | null; alpha: number; last: string | null; age: number} => {
  const tr = tl.tracks[key];
  if (!tr) return {state: null, alpha: 0, last: null, age: 0};
  const i = Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)));
  const cur = tr[i];
  let j = i;
  while (j > 0 && tr[j - 1] === cur) j--;
  const age = (i - j) / tl.hz;
  if (cur !== null) return {state: cur, alpha: j === 0 ? 1 : Math.min(1, age / fin), last: cur, age};
  const last = j > 0 ? tr[j - 1] : null;
  return {state: null, alpha: last === null ? 0 : Math.max(0, 1 - age / fout), last, age};
};
/** Wave E integ3 (opt-in helper for VI3D ringFade): when an entity switched from one non-null state to ANOTHER non-null state
 *  less than `fout` s ago, the previous state and its fade-out alpha (1 -> 0 over fout); otherwise null. Pure function of the
 *  stable track and t (no per-frame state), so seeking / rewinding gives the same picture. */
export const prevStateAt = (tl: VITimeline, key: string, t: number, fout = 0.25): {prev: string; alpha: number} | null => {
  const tr = tl.tracks[key];
  if (!tr) return null;
  const i = Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)));
  const cur = tr[i];
  if (cur === null) return null;
  let j = i;
  while (j > 0 && tr[j - 1] === cur) j--;
  if (j === 0) return null;
  const prev = tr[j - 1];
  if (prev === null) return null;
  const alpha = 1 - (i - j) / tl.hz / fout;
  return alpha > 0 ? {prev, alpha} : null;
};
export const tickAt = (tl: VITimeline, t: number) => tl.ticks[Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)))];
/** number of state changes of a key (flicker metric for QC: lower = calmer) */
export const changes = (tr: (string | null)[]) => tr.reduce((c, v, i) => c + (i > 0 && v !== tr[i - 1] ? 1 : 0), 0);
