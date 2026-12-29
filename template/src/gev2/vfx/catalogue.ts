// E2A Graphics Engine V2, tactical effects as DATA: what every effect explains, what it needs, its colour role and its timing, and how it is
// built from a measured event of <play>.intel.json. Pure (no DOM, no three.js): director, tests and scripts/gev2-vfx.mts read this list.
import type {Play} from '../../tactical/play.ts';
import type {FloorItem} from '../floorLayer';
import type {FxItem} from '../fx';
import type {Intel, IntelEvent, IntelType} from '../intel';
import type {CalmItem} from './calm';
import type {LabelItem} from './labels';
import type {V2} from './geom.ts';
import {contest, HOOP, TIMING} from './geom.ts';

export type Items = {floor: FloorItem[]; fx: FxItem[]; labels: LabelItem[]; calm: CalmItem[]};
export type Build = {clip: [number, number]; play: Play; intel: Intel; /** false = no words */ words?: boolean; /** time stands still while it is shown */ frozen?: boolean};
export type Effect = {
  name: string; purpose: string; when: string; params: string; role: 'attack' | 'defence' | 'space' | 'info' | 'error';
  /** events that drive it (empty = by hand) */ from: IntelType[];
  /** seconds: draw-on, shortest life that can be read */ draw: number; min: number;
  /** can it move with the play (live), or does it need a frozen picture to be read */ frozen?: boolean;
  /** players whose colour stays while the rest is calm */ cast: (e: IntelEvent) => string[];
  /** floor that keeps its light, see CalmItem.at */ light?: (e: IntelEvent, o: Build) => number[][];
  /** how much the rest steps back, 0..1 (default 0.45, frozen 1; 0 = not at all) */ calm?: number;
  build: (e: IntelEvent, o: Build) => Partial<Items>;
};
const F = (painter: string, args: any, clip: [number, number], o: Partial<FloorItem> = {}): FloorItem => ({painter, args, clip, in: 0.1, out: TIMING.fade, ...o});
const X = (fx: string, args: any, clip: [number, number], o: Partial<FxItem> = {}): FxItem => ({fx, args, clip, in: 0.1, out: TIMING.fade, ...o});
const W = (o: Build, text: string, on: string | number[], role: LabelItem['role'] = 'attack', more: Partial<LabelItem> = {}): LabelItem[] => (o.words === false ? [] : [{text, on, role, clip: [o.clip[0] + 0.12, o.clip[1]], in: 0.24, ...more}]);
/** one word per step of a breakdown */
const STEP: Record<string, string> = {screen_impact: 'SCREEN', advantage: 'BEATEN', help_commit: 'HELP', switch: 'SWITCH', rotation: 'ROTATE', closeout: 'LATE', open_shooter: 'OPEN', double_team: 'TWO', superiority: 'NUMBERS', open_lane: 'LANE', decision: 'READ', mismatch: 'MISMATCH'};
const all = (e: IntelEvent) => e.players;
/** who has the ball at a play second */
export const ballOf = (play: Play, t: number): string | undefined => ((play as any).ball as any[]).find((b) => (b.type === 'hold' || b.type === 'dribble') && b.from <= t + 0.02 && b.to >= t - 0.02)?.player;

/** the play's shot (release and make) from the ball events and marks */
export const shotOf = (play: Play): {id: string; t0: number; t1: number} | null => {
  const b = ((play as any).ball as any[]).find((q) => q.type === 'shot' || q.type === 'layup');
  if (!b) return null;
  const M = ((play as any).marks ?? {}) as Record<string, number>, mk = M.make ?? Object.entries(M).find(([k]) => k.endsWith('.make'))?.[1];
  return {id: b.player, t0: b.t0, t1: mk ?? b.t1};
};
/** short name of an option of a decision, from where it goes and never from a guess: LOB / ROLL near the rim, CORNER, WING, TOP, SHOT, DRIVE, FINISH */
export const optionName = (kind: string, to: V2 | null, why = ''): string => {
  if (kind !== 'pass' || !to) return kind.toUpperCase();
  if (Math.hypot(to[0] - HOOP[0], to[1] - HOOP[1]) < 4.6 && Math.abs(to[0]) < 3.4) return why.includes('overhead') ? 'LOB' : 'INSIDE';
  if (Math.abs(to[0]) > 5.6 && to[1] < 3.4) return 'CORNER';
  return Math.abs(to[0]) > 3.2 ? 'WING' : to[1] > 7 ? 'TOP' : 'INSIDE';
};
type Opt = {to: any; value: number; kind: string; name: string; over: boolean};
/** the 2-3 best real options of a decision, the chosen one always among them, strongest first, chosen last (so that it locks in at the end) */
export const optionsOf = (e: IntelEvent, at: (id: string) => V2 | null, max = 3): {options: Opt[]; taken: number} => {
  const raw = (e.geometry.options as {option: string; value: number; why?: string}[]).filter((o) => o.value >= 0.08 || o.option === e.geometry.taken).sort((a, b) => b.value - a.value);
  const tk = raw.find((o) => o.option === e.geometry.taken) ?? raw[0], keep = [...raw.filter((o) => o !== tk).slice(0, max - 1), tk];
  const options = keep.map((o) => { const id = o.option.startsWith('pass ') ? o.option.slice(5) : null, p = id ? at(id) : null; return {to: id ?? 'rim', value: o.value, kind: id ? 'pass' : o.option, name: optionName(id ? 'pass' : o.option, p, o.why), over: !!id && (o.why ?? '').includes('overhead')}; });
  // two options to the rim would lie on each other: keep the stronger one
  const seen = new Set<string>(), out = options.filter((o, i) => { const k = String(o.to); if (i === options.length - 1) return true; if (seen.has(k) || (k === 'rim' && options[options.length - 1].to === 'rim')) return false; seen.add(k); return true; });
  return {options: out, taken: out.length - 1};
};
const posAt = (o: Build, t: number) => (id: string): V2 | null => {
  const k = ((o.play as any).tracks?.[id] ?? []) as number[][];
  if (!k.length) return null;
  let i = 0;
  while (i < k.length - 2 && k[i + 1][0] <= t) i++;
  const b = k[Math.min(i + 1, k.length - 1)], u = b[0] > k[i][0] ? Math.max(0, Math.min(1, (t - k[i][0]) / (b[0] - k[i][0]))) : 0;
  return [k[i][1] + (b[1] - k[i][1]) * u, k[i][2] + (b[2] - k[i][2]) * u];
};
/** quiet side of a player for a number on the floor: 0 = toward the camera, 90 / -90 = right / left of the picture (yaw 0), farthest from everybody else */
export const quietSide = (o: Build, id: string, t0: number, t1: number): number => {
  const T = [t0, (t0 + t1) / 2, t1], all = Object.keys((o.play as any).tracks).filter((k) => k !== id);
  let best = 0, m = -1;
  for (const [deg, x, y] of [[0, 0, 1.2], [90, -1.25, 0.25], [-90, 1.25, 0.25]]) { const d = Math.min(...T.map((t) => { const p = posAt(o, t)(id)!; return Math.min(...all.map((k) => { const q = posAt(o, t)(k)!; return Math.hypot(q[0] - p[0] - x, q[1] - p[1] - y); })); })) + (deg ? 0 : 0.6) - (Math.abs(posAt(o, t0)(id)![0] + x) > 7 ? 3 : 0); if (d > m) { m = d; best = deg; } }
  return best;
};
/** what a set screen in the way adds to the time of the nearest defender (the intelligence counts it, the live measure of the painter does not) */
export const heldUp = (o: Build, e: IntelEvent): number => {
  if (e.geometry.arrival_s === undefined) return 0;
  const p = posAt(o, e.t0)(e.players[0])!, X = Object.keys((o.play as any).tracks).filter((k) => k[0] === 'X').map((id) => { const a = posAt(o, e.t0 - 0.03)(id)!, b = posAt(o, e.t0 + 0.03)(id)!; return {id, p: posAt(o, e.t0)(id)!, v: [(b[0] - a[0]) / 0.06, (b[1] - a[1]) / 0.06] as V2}; });
  const d = e.geometry.arrival_s - contest(p, X).s;
  return d > 0.06 ? Math.round(d * 100) / 100 : 0;
};
/** where an event of the breakdown happened */
export const placeOf = (e: IntelEvent): V2 | null => { const g = e.geometry; return g.point ?? (e.type === 'help_commit' || e.type === 'rotation' || e.type === 'closeout' ? g.to : null) ?? g.defender ?? g.ball ?? g.at ?? (g.attackers ? (Object.values(g.attackers)[0] as V2) : null); };
/** defenders on the move around an event, in the order they leave */
export const rotationLinks = (intel: Intel, t0 = -1, t1 = 99) => {
  const L = intel.events.filter((e) => ['help_commit', 'rotation', 'closeout'].includes(e.type) && e.t1 > t0 && e.t0 < t1).sort((a, b) => a.t0 - b.t0), out: {id: string; from: number; to: number}[] = [];
  for (const e of L) { const id = e.players[0], p = out.find((q) => q.id === id); if (p) { if (e.t0 - p.to < 0.3 && e.type !== 'closeout') p.to = Math.max(p.to, e.t1); } else out.push({id, from: e.t0, to: e.t1}); }
  return out.slice(0, 4);
};

const side = (s: number) => [3.9 * s, 1.8, 3.9 * s, 9.2, 3.1];
const weakSign = (e: IntelEvent) => (e.geometry.x_sign ? -e.geometry.x_sign : Math.sign((Object.values(e.geometry.attackers ?? {}) as V2[]).reduce((q, p) => q + p[0], 0)) || 1);
/** places and words of a breakdown, one per place, four at most, the last one always there */
const stepsOf = (e: IntelEvent, o: Build) => {
  const S: {at: V2; t: number; word: string}[] = [];
  for (const s of e.geometry.chain as {t: number; type: string; text: string}[]) {
    const near = o.intel.events.filter((v) => v.type === s.type && Math.abs(v.t0 - s.t) < 0.02), q = near.find((v) => v.text === s.text) ?? near[0], p = q && placeOf(q);
    if (p && !S.some((z) => Math.hypot(z.at[0] - p[0], z.at[1] - p[1]) < 0.75)) S.push({at: p, t: s.t, word: o.words === false ? '' : STEP[s.type] ?? ''});
  }
  return S.length > 4 ? [...S.slice(0, 3), S[S.length - 1]] : S;
};
/** everything that does not belong to the idea steps back */
export const calmFor = (E: Effect, e: IntelEvent, o: Build, k = E.calm ?? (E.frozen ? 1 : 0.45)): CalmItem[] => (k ? [{clip: [Math.max(0, o.clip[0] - 0.25), o.clip[1] + 0.25], players: [...new Set(E.cast(e).filter(Boolean))], at: E.light?.(e, o) ?? [], r: 1.35, k}] : []);

export const EFFECTS: Effect[] = [
  {name: 'playerRing', purpose: 'who matters now: ball handler, attacker, defender, helper, beaten, open', when: 'one or two players at a time; the hero of the play all the way', params: 'ids, state, r', role: 'attack', from: [], draw: 0.4, min: 0.6, cast: all, calm: 0,
    build: (e, o) => ({floor: [F('playerRing', {ids: e.players, state: e.geometry.state}, o.clip)]})},
  {name: 'spotLight', purpose: 'who matters now, lit by a coloured spotlight instead of a ring (opt-in, pair with calm)', when: 'one player at a time', params: 'ids, color, role, r, a', role: 'attack', from: [], draw: 0.45, min: 0.6, cast: all, calm: 0,
    build: (e, o) => ({floor: [F('spotLight', {ids: e.players}, o.clip)]})},
  {name: 'spot', purpose: 'the picture calms down except one to three players', when: 'before an idea, instead of a second graphic', params: 'players, r, k', role: 'info', from: [], draw: 0.3, min: 0.6, cast: all, calm: 0,
    build: (e, o) => ({calm: [{clip: o.clip, players: e.players, r: 1.5}]})},
  {name: 'route', purpose: 'where a body really goes, written by the body', when: 'a cut, a roll, a drive that decides the play', params: 'id, from, to, lead, tail', role: 'attack', from: [], draw: 0, min: 0.6, cast: all, calm: 0,
    build: (e, o) => ({floor: [F('bodyRoute', {id: e.players[0], from: e.t0, to: e.t1}, o.clip)]})},
  {name: 'ghostRoute', purpose: 'what comes next: a hollow way that fills while he runs it', when: 'frozen picture, one player', params: 'id, from, to', role: 'attack', from: [], draw: 0.5, min: 0.9, frozen: true, cast: all,
    build: (e, o) => ({floor: [F('ghostRoute', {id: e.players[0], from: e.t0, to: e.t1}, o.clip)]})},
  {name: 'passWindow', purpose: 'a pass is on: the corridor is as wide as the measured clearance, it opens and closes with the defenders', when: 'just before the pass', params: 'a, b, style, step, actual', role: 'attack', from: ['passing_window'], draw: 0.36, min: 0.6, cast: all, light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]), q = posAt(o, e.t0)(e.players[1]); return p && q ? [[...p, ...q, 1.1]] : []; },
    build: (e, o) => ({floor: [F('passWindow', {a: e.players[0], b: e.players[1], style: e.geometry.style, step: e.geometry.step, actual: e.actual}, o.clip)], labels: W(o, 'WINDOW', e.players[1])})},
  {name: 'laneReveal', purpose: 'nobody between a player and the rim', when: 'drive, roll, cut', params: 'id, to', role: 'attack', from: ['open_lane'], draw: 0.36, min: 0.6, cast: (e) => [e.players[0]], light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]); return p ? [[...p, ...HOOP, 1.1]] : []; },
    build: (e, o) => ({floor: [F('laneReveal', {id: e.players[0]}, o.clip)], labels: W(o, 'LANE OPEN', e.players[0])})},
  {name: 'screenImpact', purpose: 'the screen hits: one short bar at the contact, as long as he is held', when: 'at the contact, never before', params: 'screener, defender, at, t, held', role: 'attack', from: ['screen_impact'], draw: 0.22, min: 0.7, cast: all,
    build: (e, o) => ({floor: [F('screenImpact', {screener: e.players[0], defender: e.players[1], at: e.geometry.point, t: e.t0, held: Math.min(1.2, e.geometry.held_s ?? 0.7), clock: o.frozen ? 'clip' : undefined}, o.clip, {in: 0.05})], labels: W(o, ({back: 'BACK SCREEN', hammer: 'HAMMER SCREEN', flare: 'FLARE SCREEN', down: 'DOWN SCREEN', pin: 'PIN DOWN'} as Record<string, string>)[e.kind ?? ''] ?? 'SCREEN', e.players[0])})},
  {name: 'helpCommit', purpose: 'first the threat (ring under the ball), then the defender who leaves his man for it, last the man he leaves', when: 'the first step of the helper; the ball has to be in the picture', params: 'd, man, t0, t1, ball', role: 'defence', from: ['help_commit', 'switch'], draw: 0.36, min: 0.9, cast: all,
    build: (e, o) => ({floor: [F('helpCommit', {d: e.players[0], man: e.players[2], t0: e.t0, t1: e.t1, ball: ballOf(o.play, e.t0)}, o.clip)], labels: W(o, e.kind === 'tag' ? 'TAG' : 'HELP', e.players[0], 'defence')})},
  {name: 'rotationChain', purpose: 'who rotates, in which order', when: 'after the first help, frozen or in slow motion', params: 'links, steps', role: 'defence', from: ['rotation'], draw: 0.36, min: 1.2, cast: (e) => e.players.slice(0, 1), light: (e, o) => (e.geometry.links ?? rotationLinks(o.intel)).map((l: any) => { const p = posAt(o, l.from)(l.id)!, q = posAt(o, l.to)(l.id)!; return [...p, ...q, 0.9]; }), calm: 0.7,
    build: (e, o) => ({floor: [F('rotationChain', {links: e.geometry.links ?? rotationLinks(o.intel), steps: o.frozen}, o.clip)]})},
  {name: 'doubleTeam', purpose: 'two on the ball, and who is free behind them', when: 'trap, two at the rim', params: 'id, d, open', role: 'defence', from: ['double_team'], draw: 0.36, min: 0.9, cast: (e) => [...e.players, e.geometry.most_open],
    build: (e, o) => ({floor: [F('doubleTeam', {id: e.players[0], d: e.players.slice(1), open: e.geometry.most_open}, o.clip)], labels: W(o, 'TWO ON THE BALL', e.players[0], 'defence')})},
  {name: 'mismatch', purpose: 'big on small (or small on big) after a switch', when: 'post up, isolation after a switch', params: 'small, big', role: 'attack', from: ['mismatch'], draw: 0.36, min: 0.9, cast: all,
    build: (e, o) => { const n = (id: string) => Number(id.slice(1)), [a, b] = e.players, big = n(a) >= n(b) ? a : b; return {floor: [F('mismatch', {small: big === a ? b : a, big}, o.clip)], labels: W(o, 'MISMATCH', b)}; }},
  {name: 'weakSide', purpose: 'the side the defence has left', when: 'before a skip pass, after a help', params: 'sign, ids', role: 'space', from: ['weak_side_focus'], draw: 0.45, min: 0.9, cast: all, light: (e) => [side(weakSign(e))], calm: 0.7,
    build: (e, o) => { const s = weakSign(e); return {floor: [F('weakSide', {sign: s, ids: Object.keys(e.geometry.attackers ?? {}).slice(0, 2)}, o.clip)], labels: W(o, 'WEAK SIDE', [3.9 * s, 8.6], 'space', {kind: 'floor', px: 46})}; }},
  {name: 'emptyCorner', purpose: 'nobody in the corner: room for a drive or a cut', when: 'side pick and roll, baseline drive', params: 'at, corner', role: 'space', from: ['empty_corner'], draw: 0.36, min: 0.9, cast: () => [], light: (e) => [[6.3 * Math.sign(e.geometry.at[0]), 1.5, 2.1]], calm: 0.6,
    build: (e, o) => ({floor: [F('emptyCorner', {at: e.geometry.at, corner: e.geometry.corner}, o.clip)], labels: W(o, 'EMPTY', [5.9 * Math.sign(e.geometry.at[0]), 3.7], 'space', {kind: 'floor', px: 42})})},
  {name: 'closeoutDistance', purpose: 'how many metres the defender has to run, live: a rule from ring to ring, the figure in it', when: 'at the catch', params: 'd, o, number', role: 'defence', from: ['closeout'], draw: 0.36, min: 0.9, cast: all, light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]), q = posAt(o, e.t0)(e.players[1]); return p && q ? [[...p, ...q, 1.1]] : []; },
    build: (e, o) => ({floor: [F('closeoutDistance', {d: e.players[0], o: e.players[1]}, o.clip)]})},
  {name: 'chase', purpose: 'one rotation the way a coach counts it: order number on the defender, the way he has run, the metres that are still missing (live)', when: 'every pass after a help, slow motion', params: 'd, o, from, n, size, tail, room, side, u, open', role: 'defence', from: ['closeout'], draw: 0.36, min: 0.9, cast: all, light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]), q = posAt(o, e.t0)(e.players[1]); return p && q ? [[...p, ...q, 1.1]] : []; },
    build: (e, o) => ({floor: [F('chase', {d: e.players[0], o: e.players[1], from: e.t0, n: 1 + rotationLinks(o.intel, 0, e.t0 - 0.01).filter((l) => l.id !== e.players[0]).length}, o.clip)]})},
  {name: 'spacingGrid', purpose: 'distances between the five attackers', when: 'first picture of a play, frozen', params: 'ids, numbers', role: 'space', from: [], draw: 0.5, min: 1.2, frozen: true, cast: all, calm: 0.45,
    build: (e, o) => ({floor: [F('spacingGrid', {ids: e.players}, o.clip)]})},
  {name: 'advantagePulse', purpose: 'the first defender is beaten: the wedge between him and the line to the rim', when: 'the moment he is past the hip', params: 'a, d', role: 'attack', from: ['advantage'], draw: 0.36, min: 0.7, cast: all, light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]); return p ? [[...p, ...HOOP, 1.1]] : []; },
    build: (e, o) => ({floor: [F('advantagePulse', {a: e.players[0], d: e.players[1]}, o.clip)], labels: W(o, 'BEATEN', e.players[1], 'defence')})},
  {name: 'openShooter', purpose: 'he is open, and for how long', when: 'at the catch', params: 'id', role: 'attack', from: ['open_shooter', 'contested_catch'], draw: 0.36, min: 0.7, cast: (e) => [e.players[0]],
    build: (e, o) => ({floor: [F('contestClock', {id: e.players[0], side: quietSide(o, e.players[0], e.t0, e.t0 + 0.5), plus: heldUp(o, e), t: e.t0}, o.clip)], fx: [X('column', {on: e.players[0]}, o.clip)], labels: W(o, e.state === 'tight' ? 'NOW' : 'OPEN', e.players[0])})},
  {name: 'freeSpace', purpose: 'floor an attacker reaches before any defender', when: 'after a help, on the weak side', params: 'id, frames', role: 'space', from: ['free_space'], draw: 0.45, min: 0.9, cast: (e) => [e.players[0]], light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]); return p ? [[...p, 2.4]] : []; }, calm: 0.6,
    build: (e, o) => ({floor: [F('freeSpace', {id: e.players[0], frames: e.geometry.frames}, o.clip)], labels: W(o, 'SPACE', e.players[0], 'space')})},
  {name: 'room', purpose: 'how much floor he has: nobody of the defence is inside the disc, it shrinks while they arrive', when: 'after a help, at the catch', params: 'id, by', role: 'attack', from: ['open_shooter'], draw: 0.6, min: 0.9, cast: (e) => [e.players[0]], light: (e, o) => { const p = posAt(o, e.t0)(e.players[0]); return p ? [[...p, 2.4]] : []; },
    build: (e, o) => ({floor: [F('room', {id: e.players[0]}, o.clip), F('playerRing', {ids: [e.players[0]], state: 'open'}, o.clip)]})},
  {name: 'superiority', purpose: 'more attackers than defenders: who is nobody\'s man; with equal numbers the one defender who has two men', when: '2 v 1 at the rim, overload of a zone, 3 v 2 behind the help', params: 'att, def', role: 'attack', from: ['superiority', 'weak_side_focus'], draw: 0.45, min: 0.9, cast: all, calm: 0.55,
    build: (e, o) => { const n = e.geometry.numbers as number[], P = Object.values(e.geometry.attackers) as V2[], x = P.reduce((s, p) => s + p[0], 0) / P.length, y = Math.max(...P.map((p) => p[1])); return {floor: [F('superiority', {att: Object.keys(e.geometry.attackers), def: Object.keys(e.geometry.defenders)}, o.clip)], labels: n[0] > n[1] || e.kind === 'overload' ? W(o, e.kind === 'overload' ? 'OVERLOAD' : `${n[0]} V ${n[1]}`, [x, Math.min(11, y + 1.3)], 'attack', {kind: 'floor', px: 58}) : []}; }},
  {name: 'ballSide', purpose: 'which side the ball is on', when: 'orientation at the start, side changes', params: 'sign', role: 'attack', from: ['ball_side'], draw: 0.45, min: 0.9, cast: () => [], light: (e) => [side(e.geometry.x_sign)], calm: 0.7,
    build: (e, o) => ({floor: [F('ballSide', {sign: e.geometry.x_sign}, o.clip)], labels: W(o, 'BALL SIDE', [3.9 * e.geometry.x_sign, 8.9], 'attack', {kind: 'floor', px: 46})})},
  {name: 'shotArc', purpose: 'the way of the shot, thin, gone with the net', when: 'finish', params: 'from, to, ghost', role: 'attack', from: [], draw: 0, min: 0.6, cast: all, calm: 0,
    build: (e, o) => { const s = shotOf(o.play); return s ? {fx: [X('shotArc', {from: s.t0, to: s.t1}, o.clip, {in: 0.05, out: 0.4})]} : {}; }},
  {name: 'ballTrail', purpose: 'the eye finds the ball', when: 'every fast pass', params: 'seconds, width', role: 'attack', from: [], draw: 0, min: 0.3, cast: () => [], calm: 0,
    build: (e, o) => ({fx: [X('trail', {seconds: 0.5}, o.clip)]})},
  {name: 'breakdownChain', purpose: 'cause and consequence, step by step', when: 'replay, frozen at the finish', params: 'steps', role: 'attack', from: ['breakdown'], draw: 0.36, min: 2.2, frozen: true, cast: () => [], light: (e, o) => stepsOf(e, o).map((q) => [...q.at, 1.0]), calm: 0.8,
    build: (e, o) => ({floor: [F('breakdownChain', {steps: stepsOf(e, o)}, o.clip)]})},
  {name: 'decisionTree', purpose: 'what the player with the ball really has, and what he takes', when: 'frozen at the decision', params: 'from, options, taken, step, lock', role: 'attack', from: ['decision'], draw: 0.36, min: 2.0, frozen: true, cast: (e) => [e.players[0], ...optionsOf(e, () => null).options.map((x) => x.to as string).filter((x) => x !== 'rim')], light: (e) => (optionsOf(e, () => null).options.some((x) => x.to === 'rim') ? [[...HOOP, 0.9]] : []),
    build: (e, o) => { const now = posAt(o, e.t0), {options, taken} = optionsOf(e, (id) => { const p = ((o.play as any).ball as any[]).find((b) => b.type === 'pass' && b.from === e.players[0] && b.to === id && b.t0 >= e.t0 - 0.1 && e.geometry.taken === `pass ${id}`); return p ? posAt(o, p.t1)(id) : now(id); }), step = TIMING.step, lock = options.length * step + 0.35, [a, b] = o.clip;
      return {floor: [F('decisionTree', {from: e.players[0], options: options.map(({to, value, kind, over}) => ({to, value, kind, over})), taken, step, lock}, o.clip)],
        fx: options.filter((q) => q.over).map((q) => X('passArc', {from: e.players[0], to: q.to, taken: options.indexOf(q) === taken, delay: 0.12 + options.indexOf(q) * step, lock}, o.clip)),
        labels: o.words === false ? [] : options.map((q, i) => ({text: q.name, on: q.to === 'rim' ? [HOOP[0], HOOP[1] + 0.2] : q.to, role: i === taken ? 'attack' as const : 'space' as const, px: 38, clip: [a + 0.3 + i * step, i === taken ? b : a + lock + 0.3] as [number, number], ...(q.to === 'rim' ? {at: 'feet' as const} : {})}))}; }},
];
export const effect = (name: string) => { const e = EFFECTS.find((q) => q.name === name); if (!e) throw new Error(`gev2 vfx: no effect "${name}" (known: ${EFFECTS.map((q) => q.name).join(', ')})`); return e; };
/** the effect that explains an event */
export const effectFor = (e: IntelEvent): Effect | undefined => (e.type === 'weak_side_focus' ? effect('superiority') : EFFECTS.find((q) => q.from.includes(e.type)));
/** an event written by hand for effects that are not driven by one (rings, routes, spots) */
export const own = (players: string[], t0: number, t1: number, geometry: any = {}): IntelEvent => ({id: `own-${players.join('-')}-${t0}`, type: 'advantage', t0, t1, players, geometry, score: 1, text: '', short: '', how: 'by hand'});
export const none = (): Items => ({floor: [], fx: [], labels: [], calm: []});
export const join = (...l: Partial<Items>[]): Items => l.reduce<Items>((s, q) => ({floor: [...s.floor, ...(q.floor ?? [])], fx: [...s.fx, ...(q.fx ?? [])], labels: [...s.labels, ...(q.labels ?? [])], calm: [...s.calm, ...(q.calm ?? [])]}), none());
