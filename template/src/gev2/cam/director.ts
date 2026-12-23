// E2A Graphics Engine V2, cameras: AUTO DIRECTOR. From a play and its tactical events to the shot list of a reel:
//   where are we -> the action -> the detail that decides -> the payoff -> the whole idea again.
// Cuts only where the rules allow them (no pass in the air, no contact on the screen), 30 degrees or a clear change of size, always on the same side of
// the line ball-rim; time slows down softly around the key moment. The result is data (Gev2Spec[]): change it by hand where the lesson asks for it.
import type {Play} from '../../tactical/play.ts';
import type {Intel, IntelEvent} from '../intel.ts';
import type {CamMeta} from './check.ts';
import {checkShots, essentialOf} from './check.ts';
import {whoMatters} from './frame.ts';
import type {CamKey3} from './math.ts';
import {clamp, timeAt} from './math.ts';
import type {PresetName, PresetParams} from './presets.ts';
import {make, PRESETS} from './presets.ts';
import {badCut, goodCut} from './rules.ts';
import type {AnimLite, Flight, Stage} from './stage.ts';
import {stageOf} from './stage.ts';

export type DirectorStyle = 'signature' | 'cinematic' | 'tactical';
export type AutoShot = {anim: string; play: Play; style: string; tier?: string; fps: number; duration: number; time: [number, number][]; camera: CamKey3[]; focus: {at: number; on: string; aperture: number; range: number}[]; cam: CamMeta & {beat: Beat}};
export type Beat = 'where' | 'action' | 'detail' | 'payoff' | 'replay';
export type AutoOpts = {anim: AnimLite; style?: DirectorStyle; seconds?: number; fps?: number; aspect?: number; /** look (styles.ts) */ look?: string; tier?: string; animPath?: string;
  /** play second of the idea, when the author knows it better than the events */
  key?: number};

/** the moments of a play that a camera has to know */
export type Story = {start: number; go: number; key: number; keyEvent?: IntelEvent; keyIds: string[]; pass?: Flight; finish?: Flight; who?: string; end: number};
export const story = (s: Stage, key?: number): Story => {
  const finish = [...s.flights].reverse().find((f) => f.type !== 'pass'), pass = [...s.flights].reverse().find((f) => f.type === 'pass' && (!finish || f.t1 <= finish.t0 + 0.01));
  const focus = (s.play as any).gev2?.camera?.focus as string | undefined, before = (e: IntelEvent) => !finish || e.t0 < finish.t0;
  // the event that explains the finish: a contact first, then who gets beaten, near the decisive pass
  const w = (e: IntelEvent) => e.score + (focus && e.players.includes(focus) ? 0.5 : 0) + (e.type === 'screen_impact' ? 0.6 : e.type === 'advantage' ? 0.3 : 0) - 0.15 * Math.abs(e.t0 - (pass?.t0 ?? finish?.t0 ?? e.t0));
  const E = s.events().filter((e) => ['screen_impact', 'advantage', 'help_commit', 'closeout'].includes(e.type) && before(e)).sort((a, b) => w(b) - w(a));
  const ev = key === undefined ? E[0] : [...E].sort((a, b) => Math.abs(a.t0 - key) - Math.abs(b.t0 - key))[0], k = key ?? ev?.t0 ?? (pass ? pass.t0 : s.duration * 0.45);
  // the action starts when somebody who is not standing in his spot begins to run, or with the first pass
  let go = s.flights[0]?.t0 ?? s.duration;
  for (const id of s.ids) if (s.team(id) === 'O') for (let t = 0.1; t < go; t += 0.05) { const a = s.body(id, t).hips, b = s.body(id, t + 0.1).hips; if (Math.hypot(a[0] - b[0], a[1] - b[1]) / 0.1 > 1.3) { go = t; break; } }
  return {start: 0.1, go, key: k, keyEvent: ev, keyIds: ev?.players.slice(0, 3) ?? whoMatters(s, k, {most: 3}), pass, finish, who: finish?.from, end: Math.min(s.duration - 0.05, (finish?.t1 ?? s.duration - 0.6) + 0.55)};
};

/** clip seconds -> play seconds over `seconds`, slower around `at`: gentle (never more than 2.4 times slower than the rest) */
export const ramp = (t0: number, t1: number, seconds: number, o?: {at: number; width?: number; slow?: number}): [number, number][] => {
  const r3 = (x: number) => Math.round(x * 1e3) / 1e3, plain: [number, number][] = [[0, r3(t0)], [r3(seconds), r3(t1)]];
  if (!o) return plain;
  const w = o.width ?? 0.7, a = clamp(o.at - w / 2, t0 + 0.05, t1 - 0.1), b = clamp(o.at + w / 2, a + 0.05, t1 - 0.05), mean = (t1 - t0) / seconds, out = a - t0 + (t1 - b);
  let slow = Math.min(o.slow ?? 0.45, mean * 0.8), fast = out / Math.max(0.05, seconds - (b - a) / slow);
  for (let i = 0; i < 40 && (fast > 2.4 * slow || fast > 1.15 || fast < 0); i++) { slow *= 1.05; fast = out / Math.max(0.05, seconds - (b - a) / slow); }
  if (fast <= slow * 1.1) return plain;
  const ca = (a - t0) / fast, cb = ca + (b - a) / slow;
  return [[0, r3(t0)], [r3(ca), r3(a)], [r3(cb), r3(b)], [r3(seconds), r3(t1)]].filter((q, i, L) => !i || q[0] > L[i - 1][0] + 0.05) as [number, number][];
};

type Plan = {beat: Beat; preset: PresetName | PresetName[]; share: number; t0: number; t1: number; slow?: {at: number; width?: number; slow?: number}; p?: PresetParams; why: string; allow?: string[]};
const plan = (s: Stage, y: Story, style: DirectorStyle): Plan[] => {
  const E = s.duration - 0.05, k = y.key, f = y.finish, p = y.pass;
  // the detail: from just before the contact until its consequence shows
  // the end of the detail shot; a pass that leaves early (a lob right after the screen) covers the whole usual window: then the shot ends just before the release
  const endOf = (a: number, b: number): number => { const t = goodCut(s, k + 0.75, k + a, k + b); return badCut(s, t) ? goodCut(s, k + 0.75, k + 0.2, k + b + 0.4) : t; };
  const kt = y.keyEvent?.type, d0 = goodCut(s, k - (kt === 'screen_impact' ? 0.5 : 0.6), Math.max(0, k - 1.1), k - 0.2), d1 = endOf(0.5, 1.4);
  const beaten = kt === 'advantage', D0 = beaten ? goodCut(s, k - 0.85, Math.max(0, k - 1.4), k - 0.3) : d0, D1 = beaten ? goodCut(s, k + 0.3, k + 0.15, k + 0.9) : d1;
  const detail: PresetName = kt === 'screen_impact' ? 'screenDetail' : kt === 'advantage' ? 'feetDetail' : 'sideline';
  // the action ends after the key moment, before the decisive pass leaves
  const a1 = goodCut(s, p && p.t0 > k + 0.5 ? p.t0 - 0.12 : k + 0.6, k + 0.46, E), pay0 = p && p.t0 > k ? goodCut(s, Math.min(a1, p.t0 - 0.35), k, E) : a1;
  const shot = f?.type === 'shot', go = goodCut(s, Math.min(Math.max(0.95, y.go), Math.max(0.6, k - 0.9)), 0.35, Math.max(0.6, k - 0.7));
  const ids = kt === 'screen_impact' || kt === 'advantage' ? y.keyIds.slice(0, kt === 'advantage' ? 2 : 3) : undefined;
  const D: Plan = {beat: 'detail', preset: detail, share: 0.17, t0: D0, t1: D1, slow: {at: beaten ? k - 0.25 : k + 0.05, width: 0.5, slow: 0.3}, p: {key: k, ...(ids ? {ids} : {})}, why: y.keyEvent?.text ?? 'key moment'};
  const pay = (L: PresetName[], share: number): Plan => ({beat: 'payoff', preset: L, share, t0: pay0, t1: y.end, slow: f ? {at: f.t0 + 0.05, width: 0.45, slow: 0.45} : undefined, p: y.who ? {key: f!.t0 - 0.2, ...(L.includes('behindAttacker') ? {ids: [y.who]} : {})} : {}, why: f ? `${y.who} finishes (${f.type})` : 'end of the play'});
  const r0 = goodCut(s, Math.max(0.1, k - 0.7), 0.05, k - 0.13);
  if (style === 'tactical') return [
    {beat: 'where', preset: 'halfCourt', share: 0.15, t0: 0.05, t1: go, why: 'spacing: ten players and both corners'},
    {beat: 'action', preset: 'elevated', share: 0.3, t0: go, t1: a1, slow: {at: k + 0.1, width: 0.8, slow: 0.45}, why: 'basket up, everything that matters'},
    D, {...pay(['elevated'], 0.18)},
    {beat: 'replay', preset: 'aerial', share: 0.2, t0: r0, t1: y.end, why: 'the same idea from above: paths and spacing'}];
  if (style === 'cinematic') return [
    {beat: 'where', preset: 'intro', share: 0.2, t0: 0.05, t1: goodCut(s, go + 0.35, go, k - 0.6 > go ? k - 0.6 : go), why: 'opening crane into the court'},
    {beat: 'action', preset: 'sideline', share: 0.23, t0: goodCut(s, Math.max(0.1, k - 1.5), 0.05, k - 0.3), t1: a1, slow: {at: k + 0.1, width: 0.7, slow: 0.45}, why: 'court level, inside the action'},
    D, pay(shot ? ['behindAttacker'] : ['behindAttacker', 'sideline'], 0.22),
    {beat: 'replay', preset: 'replay', share: 0.17, t0: r0, t1: goodCut(s, k + 1, k + 0.5, E), slow: {at: k + 0.1, width: 0.6, slow: 0.35}, p: {key: k}, why: 'the key moment from another side'}];
  return [
    {beat: 'where', preset: 'intro', share: 0.16, t0: 0.05, t1: go, why: 'opening move into the tactical view'},
    {beat: 'action', preset: 'elevated', share: 0.28, t0: go, t1: a1, slow: {at: k + 0.1, width: 0.8, slow: 0.45}, why: 'basket up, everything that matters'},
    D, pay(shot ? ['behindAttacker', 'sideline'] : ['sideline', 'behindAttacker'], 0.2),
    {beat: 'replay', preset: 'elevated', share: 0.19, t0: r0, t1: y.end, why: 'the whole idea once more', p: {pitch: [40, 52], like: {pitch: 46, yaw: 0, k: 0.7}, goal: 0.17}}];
};

/** what to use when the validator does not like the first choice */
const FALL: Record<Beat, PresetName[]> = {where: ['halfCourt', 'elevated'], action: ['elevated', 'halfCourt'], detail: ['sideline', 'replay', 'elevated'], payoff: ['sideline', 'behindAttacker', 'elevated'], replay: ['elevated', 'replay', 'aerial']};
/** warnings that everybody sees: worth another try */
const UGLY = new Set(['jump-cut', 'line', 'foreground']);
const FOCUS: Record<string, [number, number]> = {tactical: [0.05, 9], wide: [0.03, 14], aerial: [0.0, 20], action: [0.08, 4], hero: [0.08, 4.5], detail: [0.09, 2.2], intro: [0.06, 8], replay: [0.08, 4]};
/** final art direction of each kind of piece (styles.ts) */
const LOOK: Record<DirectorStyle, string> = {signature: 'signatureV2', cinematic: 'cinematic3d', tactical: 'tacticalPro'};
/** (play, intel, options) -> shot list; `log` explains every decision in one line per shot */
export const autoShots = (play: Play, intel: Intel, o: AutoOpts): {shots: AutoShot[]; story: Story; log: string[]} => {
  const s = stageOf(play, o.anim, intel), style = o.style ?? 'signature', S = o.seconds ?? 22, fps = o.fps ?? 30, y = story(s, o.key), P = plan(s, y, style), log: string[] = [], shots: AutoShot[] = [];
  let after: PresetParams['after'];
  const total = P.reduce((a, b) => a + b.share, 0);
  for (const q of P) {
    // never faster than real life, never slower than a third of it
    const span = q.t1 - q.t0, seconds = Math.round(clamp((q.share / total) * S, Math.max(q.preset === 'intro' ? 2.8 : 1.5, span / 1.05), Math.max(q.preset === 'intro' ? 2.8 : 1.6, span / 0.3)) * fps) / fps, time = ramp(q.t0, q.t1, seconds, q.slow);
    const names = Array.isArray(q.preset) ? q.preset : [q.preset], main = q.beat === 'payoff' ? y.who : undefined;
    const build = (n: PresetName, own: boolean, least?: number, more: PresetParams = {}) => {
      const p = {...(q.p ?? {}), ...(n !== 'behindAttacker' && (names.length > 1 || !own) ? {ids: undefined} : {}), ...(own ? {} : {pitch: undefined, like: undefined, goal: undefined}), ...more};
      const m = make(n, s, {seconds, time, fps, aspect: o.aspect, after: after && {...after, min: least}, ...Object.fromEntries(Object.entries(p).filter(([, v]) => v !== undefined))}), role = PRESETS[n].role, [aperture, range] = FOCUS[role];
      const shot: AutoShot = {anim: o.animPath ?? `gev2/anim/${play.id}.anim.json`, play, style: o.look ?? LOOK[style], ...(o.tier ? {tier: o.tier} : {}), fps, duration: seconds, time, camera: m.keys,
        focus: [{at: 0, on: main ?? 'target', aperture, range}], cam: {beat: q.beat, role, preset: n, why: own || q.beat === 'detail' ? q.why : PRESETS[n].about, essential: essentialOf(m.framing, (c) => timeAt(time, c)), ...(q.allow ? {allow: q.allow} : {})}};
      // the director looks at his own shot with the eyes of the validator, together with the shot before
      const L = shots.length ? [shots[shots.length - 1], shot] : [shot], F = checkShots(L.map((x) => ({spec: x, stage: s})), {fps}).findings.filter((f) => f.shot === L.length);
      return {n, m, shot, cost: F.reduce((x, f) => x + (f.level === 'FAIL' ? 10 : UGLY.has(f.code) ? 3 : 0), 0), why: F.find((f) => f.level === 'FAIL' || UGLY.has(f.code))?.code};
    };
    let best = names.map((n, i) => ({...build(n, true), bias: -0.25 * i})).reduce((x, z) => (z.m.framing.score + z.bias - z.cost > x.m.framing.score + x.bias - x.cost ? z : x)), note = '';
    if (best.why === 'jump-cut') { const x = {...build(best.n, true, 44), bias: 0}; if (x.cost < best.cost) best = x; }
    // too small: once more with fewer players, so that those who stay are larger
    if (best.why === 'too-small') { const x = {...build(best.n, true, undefined, {min: 0.22}), bias: 0}; if (x.cost < best.cost) { note = '  (fewer players, larger)'; best = x; } }
    // another preset only when it is really better: players of a wide view are small
    if (best.cost) for (const n of FALL[q.beat]) if (!names.includes(n)) { const x = {...build(n, false), bias: 0}; if (x.cost + (x.m.framing.mean < 0.1 ? 5 : 0) + (best.why === 'too-small' && x.m.framing.mean < best.m.framing.mean ? 20 : 0) < best.cost) { note = `  (instead of ${best.n}: ${best.why})`; best = x; } if (!best.cost) break; }
    const {m, n, shot} = best, last = m.path(seconds), first = m.path(0);
    shots.push(shot);
    log.push(`${q.beat.padEnd(7)} ${n.padEnd(14)} ${seconds.toFixed(1)} s  play ${q.t0.toFixed(2)}-${q.t1.toFixed(2)}  yaw ${first.yaw.toFixed(0)}..${last.yaw.toFixed(0)} pitch ${last.pitch.toFixed(0)} fov ${last.fov}  players ${Math.round(100 * m.framing.mean)} % of the frame  | ${shot.cam.why}${note}`);
    after = {yaw: last.yaw, pitch: last.pitch, size: m.framing.ends[1]};
  }
  return {shots, story: y, log};
};
