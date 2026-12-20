// E2A INNOVATION LAB (2026-12-20, Wave C "vi2") - Visual Intelligence 2.x: the concepts analytics.ts did not have yet.
//
//   1. screensOf      ball screens + off-ball screens detected from the play frames (screener still next to the user's defender)
//   2. pnrCoverage    PnR coverage classifier (DROP / HEDGE / SWITCH / ICE / BLITZ) from the screener's defender and the
//                     handler's defender around the screen; labelled heuristic with its measured features, never a probability
//   3. spacingCheck   spacing rules: corners stay occupied, no crowded pairs (the screen pair excused), off-ball players adjust
//                     on a drive; a GOOD / OK / POOR grade from rule checks (counts, not a score or a probability)
//   4. rotationEvents defensive rotation sequence over time (help -> tag -> x-out / help the helper ...) from the stable role
//                     tracks of the existing timeline (analytics.ts rotationRoles is reused, not duplicated)
//   5. overlay budget max 2 VI layers per moment, by priority, sticky (hysteresis) so layers do not swap frame to frame
//
// Same honesty rules as analytics.ts: positions / velocities only from the canonical sampler; thresholds are named coaching
// heuristics (REVIEW_REQUIRED by a coach); outputs are labels with the measured reason, never probabilities.
import type {Play} from '../../tactical/play.ts';
import type {Role, V2, VIState, VITimeline} from './analytics.ts';
import {RIM, TH, closingSpeed, dist, stableCat, stateAt, viState, viTimeline, zoneOf} from './analytics.ts';

export const TH2 = {
  scanHz: 15,            // Hz of the play scan for screens (positions only, no rig heading needed)
  screenStillV: 1.0,     // m/s screener at most this fast = set (a moving screen is not detected as set)
  screenDefM: 1.4,       // m screener within this of the user's defender = in contact range
  ballScreenM: 3.2,      // m screener within this of the ball handler (ball screen)
  offUserV: 1.5,         // m/s off-ball user at least this fast (cutting off the screen)
  offUserM: 2.5,         // m off-ball user within this of the screener
  screenMinDur: 0.2,     // s a contact must last at least this long
  screenGap: 0.2,        // s gaps up to this inside one contact are bridged
  goV: 1.5,              // m/s handler speed that marks the start of the screen use ("go")
  goMax: 1.5,            // s look for the go at most this long after the set
  approach: 0.6,         // s before the set shown as the POTENTIAL screen (dashed)
  covWindow: 1.8,        // s after the go analysed for the coverage
  dropDeep: 1.2,         // m screener's defender at least this much deeper (nearer the rim) than the screener at the go = DROP
  hedgeHigh: 1.0,        // m ... less deep than this and touching the ball (hedgeTouch) = HEDGE
  hedgeTouch: 1.3,       // m screener's defender this close to the handler at some point after the go
  bothM: 1.6,            // m both defenders this close to the handler = two on the ball
  bothHedge: 0.25,       // s two on the ball at least this long = at least a hedge / show
  blitzBoth: 0.8,        // s two on the ball at least this long ...
  blitzToward: 0.2,      // m ... and the handler still moved toward the screen in the first 0.6 s (he was trapped, not turned back) = BLITZ
  switchOn: 1.6,         // m matchups exchanged: screener's defender within this of the handler and nearer him than the
                         //   handler's defender, handler's defender nearer the screener than the handler ...
  switchDur: 0.8,        // s ... for at least this long = SWITCH (a hedge shows that geometry only briefly)
  dropTouch: 1.2,        // m a deep screener's defender that never gets nearer the handler than this = DROP even if both
                         //   defenders were briefly near the ball (containment, not a hedge)
  iceTop: 0.2,           // m handler's defender at least this much higher (farther from the baseline) than the handler = top side
  iceSideX: 3.0,         // m |x| of the handler beyond which it is a side PnR (ICE is a side-PnR coverage)
  driveV: 2.5,           // m/s handler speed that makes a drive (spacing adjust rule)
  driveRim: 1.5,         // m/s handler closing speed on the rim during a drive
  driveRimM: 8.0,        // m drive only counts within this of the rim
  adjustNear: 5.0,       // m off-ball attackers within this of a driver must adjust
  staticV: 0.6,          // m/s below this an off-ball attacker is STATIC
  rotMoveV: 1.0,         // m/s closing speed on the rotation target that makes it a REAL (moving) rotation, else POTENTIAL
};

const r2 = (x: number) => Math.round(x * 100) / 100;
const speed = (s: VIState, id: string) => Math.hypot(s.vel[id][0], s.vel[id][1]);
const guardOf = (s: VIState, att: string) => Object.keys(s.matchups).find((d) => s.matchups[d] === att);
const flat = (play: Play, t: number) => viState(play, t, (_p, id, _t, f) => f.players[id].facing);

// ---------------------------------------------------------------- 1. screens
export type ScreenEv = {kind: 'ball' | 'off-ball'; screener: string; user: string; userDef: string; screenerDef?: string;
  tSet: number; tEnd: number; tGo: number; spot: V2};
const scrCache = new WeakMap<Play, ScreenEv[]>();
/** every screen of the play: an attacker standing still (<= screenStillV) within screenDefM of the defender of a team-mate who
 *  is the ball handler (ball screen, within ballScreenM) or who is cutting past (off-ball screen). Contacts shorter than
 *  screenMinDur are ignored. tGo = the handler starts to use it (ball) / closest pass of the cutter (off-ball). */
export const screensOf = (play: Play): ScreenEv[] => {
  const hit = scrCache.get(play);
  if (hit) return hit;
  const hz = TH2.scanHz, n = Math.floor(play.duration * hz);
  type Run = {kind: ScreenEv['kind']; S: string; C: string; D: string; i0: number; i1: number};
  const open: Record<string, Run> = {};
  const runs: Run[] = [];
  const states: VIState[] = [];
  for (let i = 0; i <= n; i++) {
    const s = flat(play, i / hz);
    states.push(s);
    for (const S of s.off) {
      if (speed(s, S) > TH2.screenStillV || S === s.holder) continue;   // the ball handler is never the screener
      for (const C of s.off) {
        if (C === S) continue;
        const D = guardOf(s, C);
        if (!D || dist(s.pos[S], s.pos[D]) >= TH2.screenDefM) continue;
        const ball = C === s.holder;
        if (ball ? dist(s.pos[S], s.pos[C]) >= TH2.ballScreenM : (speed(s, C) < TH2.offUserV || dist(s.pos[S], s.pos[C]) >= TH2.offUserM)) continue;
        const key = `${S}>${C}`;
        const r = open[key];
        if (r && i - r.i1 <= Math.round(TH2.screenGap * hz) + 1 && r.kind === (ball ? 'ball' : 'off-ball')) r.i1 = i;
        else { const nr: Run = {kind: ball ? 'ball' : 'off-ball', S, C, D, i0: i, i1: i}; open[key] = nr; runs.push(nr); }
      }
    }
  }
  const out: ScreenEv[] = [];
  for (const r of runs) {
    if ((r.i1 - r.i0) / hz < TH2.screenMinDur) continue;
    const s0 = states[r.i0];
    let tGo = r.i0 / hz;
    if (r.kind === 'ball') {
      for (let i = r.i0; i <= Math.min(n, r.i0 + Math.round(TH2.goMax * hz)); i++) if (speed(states[i], r.C) > TH2.goV) { tGo = i / hz; break; }
    } else {
      let best = Infinity;
      for (let i = r.i0; i <= r.i1; i++) { const d = dist(states[i].pos[r.S], states[i].pos[r.C]); if (d < best) { best = d; tGo = i / hz; } }
    }
    out.push({kind: r.kind, screener: r.S, user: r.C, userDef: r.D, screenerDef: guardOf(s0, r.S), tSet: r2(r.i0 / hz), tEnd: r2(r.i1 / hz), tGo: r2(tGo), spot: s0.pos[r.S]});
  }
  out.sort((a, b) => a.tSet - b.tSet);
  scrCache.set(play, out);
  return out;
};

// ---------------------------------------------------------------- 2. PnR coverage
export type Coverage = 'drop' | 'hedge' | 'switch' | 'ice' | 'blitz';
export type PnRRead = {screen: ScreenEv; handler: string; screener: string; handlerDef: string; screenerDef?: string;
  coverage: Coverage | null; t0: number; t1: number;
  feats: {deep: number; top: number; side: boolean; both: number; toward: number; switchT: number; touch: number};
  why: string; basis: 'labelled heuristic from defender positions around the screen (not a probability)'};
/** classify the coverage of one ball screen from the two screen defenders' positions (FEATURES, all measured):
 *  deep   = how much nearer the rim the screener's defender is than the screener at the go (m, + = below the screen)
 *  top    = how much higher (farther from the baseline) the handler's defender is than the handler at the go (m)
 *  both   = seconds with BOTH defenders within bothM of the handler in the covWindow after the go
 *  toward = metres the handler moved toward the screener in the first 0.6 s (negative = turned away / rejected)
 *  switchT= seconds with the handler's defender on the screener and the screener's defender on the handler
 *  Rules, in order: SWITCH (switchT >= switchDur) > ICE (side PnR, top side, handler goes away from the screen) > DROP (deep and
 *  never touching the ball) > BLITZ
 *  (both >= blitzBoth and handler kept coming) > HEDGE (both >= bothHedge, or high and touching) > DROP (deep >= dropDeep) > null. */
export const pnrCoverage = (play: Play, sc: ScreenEv): PnRRead => {
  const H = sc.user, S = sc.screener, X1 = sc.userDef, X5 = sc.screenerDef;
  const base = {screen: sc, handler: H, screener: S, handlerDef: X1, screenerDef: X5, t0: r2(Math.max(0, sc.tGo - 0.2)), t1: r2(Math.min(play.duration, sc.tGo + TH2.covWindow)),
    basis: 'labelled heuristic from defender positions around the screen (not a probability)' as const};
  if (!X5) return {...base, coverage: null, feats: {deep: 0, top: 0, side: false, both: 0, toward: 0, switchT: 0, touch: 99}, why: 'no screener defender'};
  const s0 = flat(play, sc.tGo);
  const deep = dist(s0.pos[S], RIM) - dist(s0.pos[X5], RIM);
  const top = s0.pos[X1][1] - s0.pos[H][1];
  const side = Math.abs(s0.pos[H][0]) > TH2.iceSideX;
  const s6 = flat(play, Math.min(play.duration, sc.tGo + 0.6));
  const toS: V2 = [s0.pos[S][0] - s0.pos[H][0], s0.pos[S][1] - s0.pos[H][1]];
  const L = Math.hypot(toS[0], toS[1]) || 1;
  const toward = ((s6.pos[H][0] - s0.pos[H][0]) * toS[0] + (s6.pos[H][1] - s0.pos[H][1]) * toS[1]) / L;
  const dt = 1 / TH2.scanHz;
  let both = 0, switchT = 0, touch = Infinity;
  for (let t = sc.tGo; t <= Math.min(play.duration, sc.tGo + TH2.covWindow) + 1e-9; t += dt) {
    const s = flat(play, t);
    const d1 = dist(s.pos[X1], s.pos[H]), d5 = dist(s.pos[X5], s.pos[H]);
    if (d1 < TH2.bothM && d5 < TH2.bothM) both += dt;
    if (d5 < TH2.switchOn && d5 < d1 && dist(s.pos[X1], s.pos[S]) < d1 && d5 < dist(s.pos[X5], s.pos[S])) switchT += dt;
    touch = Math.min(touch, d5);
  }
  const feats = {deep: r2(deep), top: r2(top), side, both: r2(both), toward: r2(toward), switchT: r2(switchT), touch: r2(touch)};
  let coverage: Coverage | null = null, why = 'no rule matched';
  if (switchT >= TH2.switchDur - 1e-9) { coverage = 'switch'; why = `${X1} takes ${S} and ${X5} takes ${H} for ${feats.switchT} s`; }
  else if (side && top > TH2.iceTop && toward < 0) { coverage = 'ice'; why = `side PnR, ${X1} on the top side (+${feats.top} m), ${H} sent away from the screen`; }
  else if (deep >= TH2.dropDeep && touch > TH2.dropTouch) { coverage = 'drop'; why = `${X5} ${feats.deep} m below the screen, protecting the rim`; }
  else if (both >= TH2.blitzBoth && toward > TH2.blitzToward) { coverage = 'blitz'; why = `${X1} and ${X5} both on ${H} for ${feats.both} s`; }
  else if (both >= TH2.bothHedge || (deep < TH2.hedgeHigh && touch < TH2.hedgeTouch)) { coverage = 'hedge'; why = `${X5} steps up to ${H} (level ${feats.deep} m, closest ${feats.touch} m) then recovers`; }
  else if (deep >= TH2.dropDeep) { coverage = 'drop'; why = `${X5} ${feats.deep} m below the screen, protecting the rim`; }
  return {...base, coverage, feats, why};
};
export const pnrReads = (play: Play): PnRRead[] => screensOf(play).filter((s) => s.kind === 'ball').map((s) => pnrCoverage(play, s));

// ---------------------------------------------------------------- 3. spacing rules
export type SpacingCheckId = 'corners' | 'crowding' | 'drive-adjust';
export type SpacingCheck = {grade: 'good' | 'ok' | 'poor'; checks: {id: SpacingCheckId; pass: boolean; na?: boolean; detail: string}[];
  corners: {L: string[]; R: string[]}; required: ('L' | 'R')[]; empty: ('L' | 'R')[]; crowded: {a: string; b: string; d: number}[];
  driving: boolean; static: string[]; basis: 'rule checks (corners occupied, crowding, drive adjust), not a score or probability'};
export const CORNER_SPOT: Record<'L' | 'R', V2> = {L: [-6.55, 1.25], R: [6.55, 1.25]};
/** spacing rules at one instant (owner brief, Wave C): corners stay occupied (the weak-side corner when the ball is on a side,
 *  at least one corner when it is in the middle), attackers do not crowd each other (an active screener + its user are excused),
 *  and on a drive the off-ball attackers near the driver adjust (move) instead of standing. */
export const spacingCheck = (play: Play, s: VIState, screens: ScreenEv[] = screensOf(play)): SpacingCheck => {
  const corners = {L: [] as string[], R: [] as string[]};
  for (const o of s.off) { const z = zoneOf(s.pos[o]); if (z === 'L corner') corners.L.push(o); else if (z === 'R corner') corners.R.push(o); }
  const hx = s.holder ? s.pos[s.holder][0] : s.ball[0];
  const side = Math.abs(hx) < TH.weakX ? 0 : Math.sign(hx);
  const required: ('L' | 'R')[] = side === 0 ? [] : [side > 0 ? 'L' : 'R'];
  const empty = (['L', 'R'] as const).filter((c) => corners[c].length === 0);
  const cornersPass = side === 0 ? empty.length < 2 : !empty.includes(required[0]);
  const active = screens.filter((sc) => s.t >= sc.tSet - 0.5 && s.t <= sc.tGo + 1.0);
  const excused = (a: string, b: string) => active.some((sc) => (sc.screener === a && sc.user === b) || (sc.screener === b && sc.user === a));
  const crowded: SpacingCheck['crowded'] = [];
  for (let i = 0; i < s.off.length; i++) for (let j = i + 1; j < s.off.length; j++) {
    const a = s.off[i], b = s.off[j], d = dist(s.pos[a], s.pos[b]);
    if (d < TH.tooClose && !excused(a, b)) crowded.push({a, b, d: r2(d)});
  }
  const h = s.holder;
  const driving = !!h && speed(s, h) > TH2.driveV && closingSpeed(s, h, RIM) > TH2.driveRim && dist(s.pos[h], RIM) < TH2.driveRimM;
  const stat = driving ? s.off.filter((o) => o !== h && dist(s.pos[o], s.pos[h!]) < TH2.adjustNear && !/corner/.test(zoneOf(s.pos[o])) && speed(s, o) < TH2.staticV) : [];
  const checks: SpacingCheck['checks'] = [
    {id: 'corners', pass: cornersPass, detail: cornersPass ? `corners ${corners.L.length ? 'L ' : ''}${corners.R.length ? 'R' : ''}occupied`.replace('corners occupied', 'no corner needed') : `${side === 0 ? 'both corners' : `weak-side ${required[0]} corner`} empty`},
    {id: 'crowding', pass: crowded.length === 0, detail: crowded.length ? crowded.map((c) => `${c.a}-${c.b} ${c.d} m`).join(', ') : `no pair under ${TH.tooClose} m`},
    {id: 'drive-adjust', pass: stat.length === 0, na: !driving, detail: !driving ? 'no drive' : stat.length ? `${stat.join(', ')} static near the drive` : 'off-ball players adjust'},
  ];
  const fails = checks.filter((c) => !c.pass && !c.na).length;
  return {grade: fails === 0 ? 'good' : fails === 1 ? 'ok' : 'poor', checks, corners, required, empty, crowded, driving, static: stat,
    basis: 'rule checks (corners occupied, crowding, drive adjust), not a score or probability'};
};

// ---------------------------------------------------------------- 4. rotation sequence (from the stable role tracks)
export const ROTATION_ROLES: Role[] = ['help', 'tag', 'low-man', 'split', 'last-man', 'help-the-helper', 'x-out'];
export type RotationEv = {t: number; defender: string; role: Role; target?: string};
/** target attacker of a rotation role, from the role's measured reason (analytics.ts rotationRoles) */
export const rotationTarget = (role: Role, why: string): string | undefined => {
  const m = role === 'tag' ? /bumps (\w+)/.exec(why) : role === 'x-out' ? /sprints at (\w+)/.exec(why) : role === 'help-the-helper' ? /covers (\w+)/.exec(why)
    : role === 'help' ? /from the (\w+)->rim/.exec(why) : null;
  return m ? m[1] : undefined;
};
/** every time a defender's STABLE primary role becomes a rotation role (help, tag, low man, split, last man, help the helper,
 *  x-out), in time order: the rotation sequence of the play */
export const rotationEvents = (play: Play, tl: VITimeline = viTimeline(play, 30)): RotationEv[] => {
  const out: RotationEv[] = [];
  for (const k of Object.keys(tl.tracks).filter((x) => x.startsWith('role:'))) {
    const d = k.slice(5), tr = tl.tracks[k];
    for (let i = 0; i < tr.length; i++) {
      const r = tr[i] as Role | null;
      if (!r || !ROTATION_ROLES.includes(r) || (i > 0 && tr[i - 1] === r)) continue;
      const row = tl.ticks[i].roles.find((x) => x.defender === d);
      out.push({t: r2(i / tl.hz), defender: d, role: r, target: row ? rotationTarget(r, row.why) : undefined});
    }
  }
  return out.sort((a, b) => a.t - b.t || a.defender.localeCompare(b.defender));
};
export const ROLE_WORD: Record<string, string> = {'low-man': 'LOW MAN', split: 'SPLIT', 'last-man': 'LAST MAN', tag: 'TAG', help: 'HELP',
  'help-the-helper': 'HELP THE HELPER', 'x-out': 'X-OUT', guess: 'GUESS', recover: 'RECOVER', 'on-ball': 'ON BALL'};
/** compact sequence text, e.g. "X5 HELP > X4 TAG > X3 X-OUT" (first event per defender+role) */
export const rotationChain = (evs: RotationEv[], roles: Role[] = ['help', 'tag', 'help-the-helper', 'x-out']): string => {
  const seen = new Set<string>();
  return evs.filter((e) => roles.includes(e.role) && !seen.has(`${e.defender}:${e.role}`) && seen.add(`${e.defender}:${e.role}`))
    .map((e) => `${e.defender} ${ROLE_WORD[e.role]}`).join(' > ');
};

// ---------------------------------------------------------------- timeline for the new layers (stable keys + hysteresis)
export type VI2Tick = {t: number; spacing: SpacingCheck};
export type VI2Timeline = {hz: number; n: number; screens: ScreenEv[]; pnr: PnRRead[]; ticks: VI2Tick[]; tracks: Record<string, (string | null)[]>};
const tl2Cache = new WeakMap<Play, VI2Timeline>();
/** raw categorical keys of the new layers: screen:<S>>C (approach | set), pnr:<S> (coverage), corner:<L|R> (filled | empty),
 *  static:<id>, rotmv:<d> (real | potential), spacing (grade) */
export const vi2Timeline = (play: Play, hz = 30): VI2Timeline => {
  const hit = tl2Cache.get(play);
  if (hit && hit.hz === hz) return hit;
  const screens = screensOf(play), pnr = pnrReads(play);
  const base = viTimeline(play, hz);
  const n = Math.floor(play.duration * hz) + 1;
  const ticks: VI2Tick[] = [];
  const raw: Record<string, string | null>[] = [];
  for (let i = 0; i < n; i++) {
    const t = i / hz;
    const s = base.ticks[Math.min(base.n - 1, i)].s;
    const sp = spacingCheck(play, s, screens);
    ticks.push({t, spacing: sp});
    const k: Record<string, string | null> = {};
    for (const sc of screens) {
      const key = `screen:${sc.screener}>${sc.user}`;
      const st = t >= sc.tSet - 1e-9 && t <= sc.tEnd + 0.15 ? 'set' : t >= sc.tSet - TH2.approach && t < sc.tSet ? 'approach' : null;
      if (st || !(key in k)) k[key] = st ?? k[key] ?? null;
    }
    for (const r of pnr) if (r.coverage && t >= r.t0 && t <= r.t1) k[`pnr:${r.screener}`] = r.coverage;
    for (const c of ['L', 'R'] as const) k[`corner:${c}`] = sp.corners[c].length ? 'filled' : (sp.required.includes(c) || (sp.required.length === 0 && sp.empty.length === 2)) ? 'empty' : null;
    for (const o of sp.static) k[`static:${o}`] = 'static';
    k.spacing = sp.grade;
    for (const row of base.ticks[Math.min(base.n - 1, i)].roles) {
      const tg = row.primary ? rotationTarget(row.primary, row.why) : undefined;
      if (row.primary && tg && ['tag', 'x-out', 'help-the-helper'].includes(row.primary)) k[`rotmv:${row.defender}`] = closingSpeed(s, row.defender, s.pos[tg]) > TH2.rotMoveV ? 'real' : 'potential';
    }
    raw.push(k);
  }
  const all = new Set<string>();
  raw.forEach((r) => Object.keys(r).forEach((x) => all.add(x)));
  const tracks: Record<string, (string | null)[]> = {};
  for (const key of all) tracks[key] = stableCat(raw.map((r) => r[key] ?? null), hz, key.startsWith('screen:') || key.startsWith('pnr:') ? 0.05 : 0.2);
  const tl = {hz, n, screens, pnr, ticks, tracks};
  tl2Cache.set(play, tl);
  return tl;
};

// ---------------------------------------------------------------- 5. overlay budget (max 2 layers per moment)
export type BudgetLayer = 'lanes' | 'attention' | 'roles' | 'advantage' | 'closeout' | 'shot' | 'spacing' | 'drive' | 'screen' | 'pnr' | 'corners' | 'rotations';
/** default priority (higher wins). PnR coverage / screen and the closeout are the decision-moment ideas; attention and drive
 *  lanes are supporting detail. Override per shot. */
export const LAYER_PRIORITY: Record<BudgetLayer, number> = {pnr: 9, closeout: 8, screen: 8, rotations: 7, roles: 7, shot: 6, lanes: 6,
  advantage: 5, corners: 4, spacing: 4, drive: 3, attention: 3};
const PREFIX: Record<BudgetLayer, string[]> = {lanes: ['lane:'], attention: ['attn:'], roles: ['role:'], advantage: ['adv:', 'late:'],
  closeout: ['closeout:'], shot: ['shot:'], spacing: ['close:'], drive: ['drive:'], screen: ['screen:'], pnr: ['pnr:'], corners: ['corner:', 'static:'], rotations: ['rotmv:']};
/** is a layer showing something at tick i (any of its stable keys non-null; drive only when a lane is open; roles ignore ON BALL) */
const activeAt = (layer: BudgetLayer, tracks: Record<string, (string | null)[]>, i: number) =>
  Object.keys(tracks).some((k) => PREFIX[layer].some((p) => k.startsWith(p)) && (() => {
    const v = tracks[k][i];
    return v !== null && v !== undefined && !(layer === 'drive' && v !== 'open') && !(layer === 'roles' && v === 'on-ball') && !(layer === 'lanes' && v === 'closed');
  })());
/** priority margin a new layer needs over the weakest kept layer to take its slot (hysteresis) */
export const PREEMPT = 2;
/** pure budget picker for one moment: at most `max` of the `active` layers, highest priority first, but a layer chosen at the
 *  previous moment is KEPT while still active (stickiness = no swapping between near-equal layers) unless a new layer beats
 *  the weakest kept one by at least PREEMPT priority points (a PnR coverage replaces the passing lanes at the screen) */
export const pickBudget = (active: BudgetLayer[], prev: BudgetLayer[], max = 2, prio: Partial<Record<BudgetLayer, number>> = {}): BudgetLayer[] => {
  const P = (l: BudgetLayer) => prio[l] ?? LAYER_PRIORITY[l];
  const ord = (a: BudgetLayer, b: BudgetLayer) => P(b) - P(a) || a.localeCompare(b);
  const keep = prev.filter((l) => active.includes(l)).sort(ord).slice(0, max);
  const rest = active.filter((l) => !keep.includes(l)).sort(ord);
  for (const l of rest) {
    if (keep.length < max) { keep.push(l); continue; }
    keep.sort(ord);
    const weakest = keep[keep.length - 1];
    if (P(l) >= P(weakest) + PREEMPT) keep[keep.length - 1] = l;
  }
  return keep.sort(ord);
};
export type BudgetTrack = {hz: number; n: number; picks: BudgetLayer[][]; requested: BudgetLayer[]};
const budCache = new WeakMap<Play, Map<string, BudgetTrack>>();
/** budget over the whole play (memoised): requested layers -> at most `max` per tick, sticky, then a 0.2 s dwell per layer */
export const budgetTrack = (play: Play, requested: BudgetLayer[], max = 2, prio: Partial<Record<BudgetLayer, number>> = {}, hz = 30): BudgetTrack => {
  const ck = `${requested.join(',')}|${max}|${JSON.stringify(prio)}|${hz}`;
  let m = budCache.get(play);
  if (!m) { m = new Map(); budCache.set(play, m); }
  const hit = m.get(ck);
  if (hit) return hit;
  const tracks = {...viTimeline(play, hz).tracks, ...vi2Timeline(play, hz).tracks};
  const n = Math.floor(play.duration * hz) + 1;
  const raw: BudgetLayer[][] = [];
  let prev: BudgetLayer[] = [];
  for (let i = 0; i < n; i++) { prev = pickBudget(requested.filter((l) => activeAt(l, tracks, i)), prev, max, prio); raw.push(prev); }
  // per-layer dwell (a layer must stay picked 0.2 s to appear, 0.3 s absent to go), then re-cap at max keeping priority order
  const per: Record<string, (string | null)[]> = {};
  for (const l of requested) per[l] = stableCat(raw.map((p) => (p.includes(l) ? 'on' : null)), hz);
  const P = (l: BudgetLayer) => prio[l] ?? LAYER_PRIORITY[l];
  const picks = raw.map((_, i) => requested.filter((l) => per[l][i] === 'on').sort((a, b) => P(b) - P(a) || a.localeCompare(b)).slice(0, max));
  const bt = {hz, n, picks, requested};
  m.set(ck, bt);
  return bt;
};
/** layers allowed at play time t, each with a fade alpha (0.25 s in, 0.3 s out) */
export const budgetAt = (bt: BudgetTrack, t: number): {layer: BudgetLayer; alpha: number}[] => {
  const tl = {hz: bt.hz, n: bt.n, ticks: [], tracks: Object.fromEntries(bt.requested.map((l) => [l, bt.picks.map((p) => (p.includes(l) ? 'on' : null))]))} as unknown as VITimeline;
  return bt.requested.map((l) => ({layer: l, alpha: stateAt(tl, l, t).alpha})).filter((x) => x.alpha > 0.001);
};
