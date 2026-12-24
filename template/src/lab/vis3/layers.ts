// E2A INNOVATION LAB S2 (2026-12-21) - TEAM B "vis3": pure analytics for the next-generation court-anchored layers.
//
// Every function reads REAL positions / velocities from the canonical sampler (viState) at the asked instant, plus play
// metadata (`bodies` = [height m, build], `defAssign` switches, `ball` events). No hand-placed graphics, no probabilities,
// no gaze: cones are BODY ORIENTATION (rig heading) only. Categorical results go through the same Schmitt filter as VI 2.0
// (stableCat) in vis3Timeline, so labels never flicker. Thresholds = named constants (coaching heuristics, REVIEW_REQUIRED).
import type {Play} from '../../tactical/play.ts';
import type {V2, VIState} from '../vi/analytics.ts';
import {RIM, TH, dist, passesOf, rotationRoles, segDist, stableCat, timeFor, reachIn, viState} from '../vi/analytics.ts';
import type {ScreenEv} from '../vi/analytics2.ts';
import {screensOf} from '../vi/analytics2.ts';
import type {SpaceField} from './space.ts';
import {SP, pockets, spaceDelta, spaceField} from './space.ts';

export const TH3 = {
  // numerical superiority
  supR: 6.5,          // m attackers within this of the ball count for the ball-side group
  engageM: 3.0,       // m a defender is "engaged" if this close to a group attacker ...
  behindM: 0.75,      // ... and not more than this farther from the rim than him (else he is beaten / behind the play)
  // mismatch
  mmHeight: 0.15,     // m height difference (play.bodies) that makes a SIZE mismatch
  mmGuardM: 2.2,      // m the assigned (or switched) defender must be within this of his man for the tag to show
  // gauge
  gaugeStep: 0.1,     // m display resolution of the live distance
  gaugeDead: 0.06,    // m dead-band: the shown value changes only when the raw distance moved this far from it
  // screen wedge
  wedgeLook: 0.7,     // s path window after the screen is used (user path and defender path directions)
  wedgeLead: 0.6,     // s before the set when the screen shows as POTENTIAL (dashed)
  wedgeBlockM: 0.75,  // m screener within this of the defender's straight line to the user = the screen is IN THE WAY
  // influence cones
  coneHalf: 55,       // deg half-angle of the reach cone around the body heading
  coneT: 0.5,         // s reach horizon (defender reach in this time + arm)
  coneMax: 3.2,       // m cap of the cone radius
  // cuts
  cutV: 2.8,          // m/s off-ball attacker speed for a cut
  cutRimV: 1.5,       // m/s closing speed toward the rim for a cut
  cutMin: 0.3,        // s minimum cut duration
  cutLook: 0.4,       // s field "before" is taken this long before the cut starts
  // positioning errors
  driveV: 2.5,        // m/s holder closing speed to the rim = drive
  driveRim: 6.5,      // m only drives that get inside this distance of the rim
  helpGrace: 0.5,     // s after the drive starts the helper must be on the help line (TH.helpLine)
  helpOccupied: 1.5,  // m (vis3int) a defender this close to an off-ball attacker who is himself in the drive lane (within
                      //   TH.helpLine of the holder->rim line: post / dunker spot) is guarding the lane already (fronting the
                      //   post, dunker): he is not the designated helper, leaving him would give the dump-off
  helpAttach: 1.0,    // s ... and he was already that close to the same attacker this long before the drive started
  deepPerim: 6.0,     // m own man at least this far from the rim = perimeter threat (closeout rule applies)
  deepMargin: 0.15,   // s closeout slower than pass + catch-and-shoot by more than this = TOO DEEP
  // post-screen window
  winOpen: 2.0,       // m nearest-defender gap that opens the window (= TH.openSep)
  winClose: 1.4,      // m gap below which the window is closed (hysteresis)
  winLook: 2.5,       // s horizon after the screen is used
};
const r1 = (x: number) => Math.round(x * 10) / 10;
const r2 = (x: number) => Math.round(x * 100) / 100;
const flatS = (play: Play, t: number) => viState(play, t, (_p, id, _t, f) => f.players[id].facing);

// ================================================================ 1. numerical superiority (ball side)
export type Superiority = {label: string; att: string[]; def: string[]; side: number} | null;
/** ball-side group: attackers within supR of the ball on its side (|x| strip of 1 m tolerance); defenders count only if
 *  ENGAGED (close to a group attacker and not behind him relative to the rim). Superiority when att > def and att >= 2.
 *  Labels capped to the readable 2v1 / 3v2 / 2v0 / 3v1 forms (att <= 3). */
export const superiority = (s: VIState): Superiority => {
  const bp: V2 = s.holder ? s.pos[s.holder] : [s.ball[0], s.ball[1]];
  if (s.inFlight === 'shot' || s.inFlight === 'layup') return null;
  const side = Math.abs(bp[0]) < TH.weakX ? 0 : Math.sign(bp[0]);
  const onSide = (p: V2) => side === 0 || p[0] * side > -1.0;
  const att = s.off.filter((o) => dist(s.pos[o], bp) <= TH3.supR && onSide(s.pos[o]))
    .sort((a, b) => dist(s.pos[a], bp) - dist(s.pos[b], bp)).slice(0, 3);
  if (att.length < 2) return null;
  const def = s.def.filter((d) => att.some((o) => dist(s.pos[d], s.pos[o]) <= TH3.engageM && dist(s.pos[d], RIM) <= dist(s.pos[o], RIM) + TH3.behindM));
  if (att.length <= def.length) return null;
  return {label: `${att.length}v${def.length}`, att: att.slice().sort(), def: def.slice().sort(), side};
};

// ================================================================ 2. mismatch (play metadata only)
export type Mismatch = {defender: string; attacker: string; dh: number; kind: 'size' | 'speed'; basis: 'play.bodies height'} | null;
/** current assignment of a defender: last `defAssign` entry at or before t, else `guards` */
export const assignedAt = (play: Play, d: string, t: number): string | undefined => {
  const da = (play as unknown as {defAssign?: Record<string, {t: number; guards: string}[]>}).defAssign?.[d];
  if (da && da.length) { let g = da[0].guards; for (const e of da) if (e.t <= t + 1e-9) g = e.guards; return g; }
  return play.players.find((p) => p.id === d)?.guards;
};
/** mismatches at t: only when the play carries `bodies` for both players (else nothing - never guessed from names).
 *  size = defender shorter by >= mmHeight (post-up threat); speed = defender taller/heavier by >= mmHeight on a guard. */
export const mismatches = (play: Play, s: VIState): NonNullable<Mismatch>[] => {
  const bodies = (play as unknown as {bodies?: Record<string, [number, number]>}).bodies;
  if (!bodies) return [];
  const out: NonNullable<Mismatch>[] = [];
  for (const d of s.def) {
    const o = assignedAt(play, d, s.t);
    if (!o || !bodies[d] || !bodies[o] || dist(s.pos[d], s.pos[o]) > TH3.mmGuardM) continue;
    const dh = r2(bodies[o][0] - bodies[d][0]);
    if (Math.abs(dh) >= TH3.mmHeight) out.push({defender: d, attacker: o, dh, kind: dh > 0 ? 'size' : 'speed', basis: 'play.bodies height'});
  }
  return out;
};

// ================================================================ 3. distance gauge (live metres, dead-band display)
/** displayed distance track between a and b at hz: rounded to gaugeStep and only updated when the raw value has moved more
 *  than gaugeDead away from the shown value (no digit flicker at a rounding boundary). Deterministic, sequential. */
export const gaugeTrack = (play: Play, a: string, b: string, hz = 30): number[] => {
  const n = Math.floor(play.duration * hz) + 1, out: number[] = [];
  let shown = NaN;
  for (let i = 0; i < n; i++) {
    const s = flatS(play, i / hz);
    const raw = dist(s.pos[a], s.pos[b]);
    if (!Number.isFinite(shown) || Math.abs(raw - shown) > TH3.gaugeStep / 2 + TH3.gaugeDead) shown = Math.round(raw / TH3.gaugeStep) * TH3.gaugeStep;
    out.push(r1(shown));
  }
  return out;
};

// ================================================================ 4. screen angle wedge
export type ScreenWedge = {screen: ScreenEv; spot: V2; userDir: V2; defDir: V2; angle: number; inWay: boolean; blockGap: number};
const unit = (v: V2): V2 => { const L = Math.hypot(v[0], v[1]); return L < 1e-6 ? [0, 0] : [v[0] / L, v[1] / L]; };
/** screen direction (the user's path off the screen) vs the defender's path over [tGo, tGo + wedgeLook]; angle between them
 *  (deg); inWay = the screener stood within wedgeBlockM of the defender's straight line to the user at tGo (measured). */
export const screenWedge = (play: Play, sc: ScreenEv): ScreenWedge => {
  const t0 = Math.max(0, sc.tGo - 0.1), t1 = Math.min(play.duration, sc.tGo + TH3.wedgeLook);
  const a = flatS(play, t0), b = flatS(play, t1);
  const userDir = unit([b.pos[sc.user][0] - a.pos[sc.user][0], b.pos[sc.user][1] - a.pos[sc.user][1]]);
  const defDir = unit([b.pos[sc.userDef][0] - a.pos[sc.userDef][0], b.pos[sc.userDef][1] - a.pos[sc.userDef][1]]);
  const ang = Math.acos(Math.max(-1, Math.min(1, userDir[0] * defDir[0] + userDir[1] * defDir[1]))) * 180 / Math.PI;
  const g = flatS(play, sc.tGo);
  const blockGap = segDist(g.pos[sc.screener], g.pos[sc.userDef], g.pos[sc.user]).d;
  return {screen: sc, spot: sc.spot, userDir, defDir, angle: Math.round(ang), inWay: blockGap <= TH3.wedgeBlockM, blockGap: r2(blockGap)};
};
/** phase of a screen at t: potential (approach, dashed) / real (set..used+look, solid) / null */
export const wedgePhase = (sc: ScreenEv, t: number): 'potential' | 'real' | null =>
  t >= sc.tSet - TH3.wedgeLead && t < sc.tSet ? 'potential' : t >= sc.tSet && t <= Math.max(sc.tEnd, sc.tGo + TH3.wedgeLook) ? 'real' : null;

// ================================================================ 5. help / influence cones (body orientation only)
export type Cone = {defender: string; c: V2; heading: number; half: number; r: number; basis: 'body orientation (rig heading), not gaze'};
/** reach cone of each defender: arm + distance he covers in coneT s along his body heading (closing speed along it). */
export const influenceCones = (s: VIState): Cone[] => s.def.map((d) => {
  const h = s.heading[d];
  const vAlong = Math.max(0, s.vel[d][0] * Math.cos(h) + s.vel[d][1] * Math.sin(h));
  const r = Math.min(TH3.coneMax, TH.defReach + reachIn(TH3.coneT, vAlong));
  return {defender: d, c: s.pos[d], heading: h, half: (TH3.coneHalf * Math.PI) / 180, r: r2(r), basis: 'body orientation (rig heading), not gaze'};
});

// ================================================================ 6. cuts + space created (delta of the space map)
export type Cut = {cutter: string; t0: number; t1: number};
const cutCache = new WeakMap<Play, Cut[]>();
/** off-ball cuts: attacker without the ball, speed > cutV and closing on the rim > cutRimV for >= cutMin s */
export const cutsOf = (play: Play, hz = 15): Cut[] => {
  const hit = cutCache.get(play);
  if (hit) return hit;
  const n = Math.floor(play.duration * hz), out: Cut[] = [];
  const open: Record<string, number> = {};
  for (let i = 0; i <= n + 1; i++) {
    const s = i <= n ? flatS(play, i / hz) : null;
    for (const o of play.players.filter((p) => p.team === 'O').map((p) => p.id)) {
      let on = false;
      if (s && o !== s.holder) {
        const v = s.vel[o], p = s.pos[o], L = dist(p, RIM) || 1;
        const toRim = (v[0] * (RIM[0] - p[0]) + v[1] * (RIM[1] - p[1])) / L;
        on = Math.hypot(v[0], v[1]) > TH3.cutV && toRim > TH3.cutRimV;
      }
      if (on && open[o] === undefined) open[o] = i;
      if (!on && open[o] !== undefined) { if ((i - open[o]) / hz >= TH3.cutMin) out.push({cutter: o, t0: r2(open[o] / hz), t1: r2(i / hz)}); delete open[o]; }
    }
  }
  out.sort((a, b) => a.t0 - b.t0 || a.cutter.localeCompare(b.cutter));
  cutCache.set(play, out);
  return out;
};
export type CutSpace = {cut: Cut; before: SpaceField; now: SpaceField; d: Int8Array; gained: number; created: number; lane: number};
/** space opened by a cut at time t (t inside or shortly after the cut): field now vs field cutLook s before the cut started.
 *  `lane` = gained m^2 within 1.6 m of the cutter (his own lane), `created` = gained m^2 elsewhere (space left behind by the
 *  defence reacting to the cut). */
export const cutSpace = (play: Play, cut: Cut, t: number, cell = SP.cell): CutSpace => {
  const before = spaceField(flatS(play, Math.max(0, cut.t0 - TH3.cutLook)), cell);
  const s = flatS(play, t);
  const now = spaceField(s, cell);
  const dd = spaceDelta(before, now);
  let lane = 0, created = 0;
  const cp = s.pos[cut.cutter];
  for (let i = 0; i < dd.d.length; i++) if (dd.d[i] === 1) {
    const c: V2 = [now.x0 + ((i % now.nx) + 0.5) * cell, now.y0 + (Math.floor(i / now.nx) + 0.5) * cell];
    if (dist(c, cp) <= 1.6) lane++; else created++;
  }
  const a = cell * cell;
  return {cut, before, now, d: dd.d, gained: dd.gained, created: r1(created * a), lane: r1(lane * a)};
};

// ================================================================ 7. positioning errors (red, measurable vs a rule)
export type PosError = {defender: string; rule: 'help-late' | 'too-deep'; value: number; unit: 's' | 'm'; text: string; ref: V2};
/** drives: holder closing on the rim faster than driveV, getting inside driveRim (start time = first such tick) */
export const drivesOf = (play: Play, hz = 15): {holder: string; t0: number; t1: number}[] => {
  const n = Math.floor(play.duration * hz), out: {holder: string; t0: number; t1: number}[] = [];
  let cur: {holder: string; t0: number; t1: number; deep: boolean} | null = null;
  for (let i = 0; i <= n; i++) {
    const s = flatS(play, i / hz), h = s.holder;
    let on = false;
    if (h) { const p = s.pos[h], v = s.vel[h], L = dist(p, RIM) || 1; on = (v[0] * (RIM[0] - p[0]) + v[1] * (RIM[1] - p[1])) / L > TH3.driveV; }
    if (on && h && (!cur || cur.holder !== h)) { if (cur && cur.deep) out.push(cur); cur = {holder: h, t0: i / hz, t1: i / hz, deep: false}; }
    if (on && cur && h === cur.holder) { cur.t1 = i / hz; if (dist(s.pos[h!], RIM) < TH3.driveRim) cur.deep = true; }
    if (!on && cur && i / hz - cur.t1 > 0.2) { if (cur.deep) out.push(cur); cur = null; }
  }
  if (cur && cur.deep) out.push(cur);
  return out.map((d) => ({holder: d.holder, t0: r2(d.t0), t1: r2(d.t1)}));
};
/** errors at t:
 *  HELP LATE - during a drive, from drive start + helpGrace, the off-ball defender nearest to the holder->rim line is still
 *    farther than TH.helpLine from it. value = seconds late (t - start - grace) once it reads.
 *  TOO DEEP - ball held, no drive: an off-ball defender whose man is a perimeter threat (>= deepPerim from the rim) needs
 *    longer to contest (reaction + run to 1 m short) than the pass + catch-and-shoot (dist / passSpeed + shotLook) by more
 *    than deepMargin. value = metres too far (excess time converted at the recovery speed). */
export const positioningErrors = (play: Play, s: VIState, drives = drivesOf(play), rotation?: Set<string>): PosError[] => {
  const out: PosError[] = [];
  const h = s.holder;
  if (!h) return out;
  const hp = s.pos[h];
  const dv = drives.find((d) => d.holder === h && s.t >= d.t0 && s.t <= d.t1 + 0.3);
  if (dv) {
    // the designated helper is fixed once per drive (nearest off-ball defender to the drive line at start + grace)
    const helper = driveHelper(play, dv);
    const late = s.t - dv.t0 - TH3.helpGrace;
    if (helper && late > 0) {
      const g = segDist(s.pos[helper], hp, RIM);
      if (g.d > TH.helpLine) out.push({defender: helper, rule: 'help-late', value: r1(late), unit: 's', text: `HELP LATE ${r1(late).toFixed(1)} S`, ref: g.c});
    }
    return out;
  }
  if (s.inFlight) return out;
  const onBall = s.def.slice().sort((a, b) => dist(s.pos[a], hp) - dist(s.pos[b], hp))[0];
  // defenders in a rotation role by design (help / tag / low man / split ...) are not "too deep": that is the scheme
  const inRotation = rotation ?? new Set(rotationRoles(play, s).filter((r) => r.primary && r.primary !== 'on-ball').map((r) => r.defender));
  for (const d of s.def) {
    if (d === onBall || inRotation.has(d)) continue;
    const man = s.matchups[d];
    // the man must be a perimeter threat and NOT part of the ball action (screener / handler within 3 m of the ball)
    if (!man || man === h || dist(s.pos[man], RIM) < TH3.deepPerim || dist(s.pos[man], hp) < 3.0) continue;
    const need = TH.defReact + timeFor(Math.max(0, dist(s.pos[d], s.pos[man]) - TH.contestM), 0);
    const have = dist(hp, s.pos[man]) / TH.passSpeed + TH.shotLook;
    const excess = need - have;
    if (excess > TH3.deepMargin) out.push({defender: d, rule: 'too-deep', value: r1(excess * TH.recoverV), unit: 'm', text: `TOO DEEP ${r1(excess * TH.recoverV).toFixed(1)} M`, ref: s.pos[man]});
  }
  return out;
};
const helperCache = new WeakMap<Play, Map<string, string | undefined>>();
/** designated helper of a drive: the off-ball defender (not the holder's nearest, not one already guarding an attacker who
 *  stands in the drive lane) closest to the holder->rim line at drive start + helpGrace (fixed for the whole drive, so the
 *  error never jumps from one defender to another) */
export const driveHelper = (play: Play, dv: {holder: string; t0: number}): string | undefined => {
  let m = helperCache.get(play);
  if (!m) { m = new Map(); helperCache.set(play, m); }
  const k = `${dv.holder}@${dv.t0}`;
  if (m.has(k)) return m.get(k);
  const s = flatS(play, Math.min(play.duration, dv.t0 + TH3.helpGrace));
  const hp = s.pos[dv.holder];
  const onBall = s.def.slice().sort((a, b) => dist(s.pos[a], hp) - dist(s.pos[b], hp))[0];
  const cands = s.def.filter((d) => d !== onBall).map((d) => ({d, g: segDist(s.pos[d], hp, RIM).d})).sort((a, b) => a.g - b.g || a.d.localeCompare(b.d));
  // vis3int fix (switch-b-drive): live occupancy, not the static `guards` matchups (they do not follow a switch). A defender on
  // an attacker who stands in the drive lane is already in help position by guarding him; the help that can be late comes from
  // the next defender. If every candidate is occupied, fall back to the nearest (previous rule).
  // Narrow on purpose (only the SWITCH case): the defender whose assigned man is the driver (he switched off him) and who has
  // been attached to an attacker standing in the drive lane since helpAttach s before the drive (post front after the switch).
  // A tagger who rotates onto the roller, or a defender staying attached to his own back-screener, keeps the previous rule.
  const s0 = flatS(play, Math.max(0, dv.t0 - TH3.helpAttach));
  const occupied = (d: string) => s.matchups[d] === dv.holder && s.off.some((o) => o !== dv.holder && segDist(s.pos[o], hp, RIM).d < TH.helpLine
    && dist(s.pos[o], s.pos[d]) < TH3.helpOccupied && dist(s0.pos[o], s0.pos[d]) < TH3.helpOccupied);
  const h = (cands.find((c) => !occupied(c.d)) ?? cands[0])?.d;
  m.set(k, h);
  return h;
};

// ================================================================ 8. post-screen advantage window
export type AdvWindow = {screen: ScreenEv; user: string; t0: number; t1: number; dur: number; peak: number; tPeak: number} | null;
/** after the screen is used: gap(t) = user's nearest-defender distance. Window opens when gap >= winOpen, closes when it
 *  falls below winClose (hysteresis), the ball is released by the user, or the horizon ends. null = the screen created none. */
export const advantageWindow = (play: Play, sc: ScreenEv, hz = 30): AdvWindow => {
  const tA = sc.tGo, tB = Math.min(play.duration, sc.tGo + TH3.winLook);
  const rel = play.ball.filter((b) => b.type !== 'hold' && ((b as {from?: string}).from === sc.user || (b as {player?: string}).player === sc.user))
    .map((b) => (b as {t0: number}).t0).filter((x) => x > tA).sort((a, b) => a - b)[0] ?? Infinity;
  let t0 = -1, t1 = -1, peak = 0, tPeak = 0;
  for (let t = tA; t <= tB + 1e-9; t += 1 / hz) {
    const s = flatS(play, t);
    const gap = Math.min(...s.def.map((d) => dist(s.pos[d], s.pos[sc.user])));
    if (t0 < 0) { if (gap >= TH3.winOpen) { t0 = t; peak = gap; tPeak = t; } continue; }
    if (gap > peak) { peak = gap; tPeak = t; }
    if (gap < TH3.winClose || t >= rel) { t1 = t; break; }
  }
  if (t0 < 0) return null;
  if (t1 < 0) t1 = tB;
  return {screen: sc, user: sc.user, t0: r2(t0), t1: r2(t1), dur: r2(t1 - t0), peak: r2(peak), tPeak: r2(tPeak)};
};

// ================================================================ 9. spotlight / isolation (target resolution)
export type SpotTarget = {player: string; r?: number} | {area: V2; r: number};
/** centre + radius of the lit area at t (player: his live position, radius r or 1.6 m) */
export const spotlightAt = (s: VIState, tg: SpotTarget): {c: V2; r: number} =>
  'player' in tg ? {c: s.pos[tg.player], r: tg.r ?? 1.6} : {c: tg.area, r: tg.r};

// ================================================================ timeline with hysteresis (stable keys)
export type Vis3Tick = {t: number; sup: Superiority; mm: NonNullable<Mismatch>[]; err: PosError[]; pockets: {key: string; area: number}[]};
export type Vis3Timeline = {hz: number; n: number; ticks: Vis3Tick[]; tracks: Record<string, (string | null)[]>; screens: ScreenEv[];
  wedges: ScreenWedge[]; windows: NonNullable<AdvWindow>[]; cuts: Cut[]; drives: {holder: string; t0: number; t1: number}[]};
const tlCache = new WeakMap<Play, Map<number, Vis3Timeline>>();
/** analyses the play once at hz (memoised per play object). Keys: sup (label), mm:<D> (kind), err:<D> (rule),
 *  pocket:<zone> ('open'). Space pockets are computed at a coarser 0.5 m grid for the timeline (speed). */
export const vis3Timeline = (play: Play, hz = 15): Vis3Timeline => {
  let m = tlCache.get(play);
  if (!m) { m = new Map(); tlCache.set(play, m); }
  const hit = m.get(hz);
  if (hit) return hit;
  const n = Math.floor(play.duration * hz) + 1;
  const drives = drivesOf(play);
  const ticks: Vis3Tick[] = [];
  const raw: Record<string, string | null>[] = [];
  for (let i = 0; i < n; i++) {
    const t = i / hz, s = flatS(play, t);
    const sup = superiority(s), mm = mismatches(play, s), err = positioningErrors(play, s, drives);
    const pk = pockets(spaceField(s, 0.5)).slice(0, 3).map((p) => ({key: p.key, area: p.area}));
    ticks.push({t, sup, mm, err, pockets: pk});
    const k: Record<string, string | null> = {sup: sup ? sup.label : null};
    for (const x of mm) k[`mm:${x.defender}`] = x.kind;
    for (const e of err) k[`err:${e.defender}`] = e.rule;
    for (const p of pk) k[p.key] = 'open';
    raw.push(k);
  }
  const all = new Set<string>();
  raw.forEach((r) => Object.keys(r).forEach((k) => all.add(k)));
  const tracks: Record<string, (string | null)[]> = {};
  for (const k of all) tracks[k] = stableCat(raw.map((r) => r[k] ?? null), hz);
  const screens = screensOf(play);
  const tl: Vis3Timeline = {hz, n, ticks, tracks, screens, wedges: screens.map((sc) => screenWedge(play, sc)),
    windows: screens.map((sc) => advantageWindow(play, sc)).filter((w): w is NonNullable<AdvWindow> => !!w), cuts: cutsOf(play), drives};
  m.set(hz, tl);
  return tl;
};
/** stable state + fade at t for a vis3 key (same contract as vi/analytics stateAt) */
export const vis3StateAt = (tl: Vis3Timeline, key: string, t: number, fin = 0.25, fout = 0.3): {state: string | null; alpha: number; last: string | null} => {
  const tr = tl.tracks[key];
  if (!tr) return {state: null, alpha: 0, last: null};
  const i = Math.max(0, Math.min(tl.n - 1, Math.round(t * tl.hz)));
  const cur = tr[i];
  let j = i;
  while (j > 0 && tr[j - 1] === cur) j--;
  const age = (i - j) / tl.hz;
  if (cur !== null) return {state: cur, alpha: j === 0 ? 1 : Math.min(1, age / fin), last: cur};
  const last = j > 0 ? tr[j - 1] : null;
  return {state: null, alpha: last === null ? 0 : Math.max(0, 1 - age / fout), last};
};
export {passesOf};
