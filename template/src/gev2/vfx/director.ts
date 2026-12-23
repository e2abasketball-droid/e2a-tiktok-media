// E2A Graphics Engine V2, tactical effects: THE DIRECTOR. Reads the measured events of a play and decides what is explained, in which order, when,
// and for how long. Rules (tested in vfx.test.ts):
//   one idea at a time; never more than `max` overlays (ideas + the ring of the man with the ball); a word can be read for at least 0.9 s;
//   a graphic never starts before what it says is true and does not outlive it; when the play is faster than the eye, time slows down or stands
//   still; a decision always stands still. Nothing is invented: every beat carries the id of its event.
import type {Play} from '../../tactical/play.ts';
import type {Intel, IntelEvent, IntelType} from '../intel';
import type {Items} from './catalogue.ts';
import {calmFor, effect, effectFor, join, optionsOf, own, shotOf} from './catalogue.ts';
import {TIMING} from './geom.ts';
import type {Key} from './time.ts';
import {clipAt, round, Timeline} from './time.ts';

export type Beat = {id: string; /** clip seconds */ clip: [number, number]; /** play seconds */ t: [number, number]; kind: 'setup' | 'payoff' | IntelType; players: string[]; /** short word for a title */ text: string;
  /** full measured sentence, for the script */ detail: string; frozen: boolean; effect?: string; event?: string;
  /** what has to be in the picture while it lasts, most important first: for the camera */ see: {players: string[]; rim: boolean}};
export type DirectOpt = {
  /** what is taught: free text ("spain", "low man", "closeout" ...), a key of LESSONS, or "auto" (read from the play). Without a lesson the director tells the
   *  general chain: what set him free -> the first advantage -> the decision -> the finish */ lesson?: string;
  /** overlays at the same time */ max?: number;
  /** the story by hand: event ids ("decision-10") or types, in play order */ beats?: string[];
  /** ideas chosen by the director */ ideas?: number; from?: number; to?: number; freeze?: boolean; words?: boolean};
export type Directed = Items & {time: Key[]; duration: number; beats: Beat[]};

/** how much an event explains by itself */
const BASE: Partial<Record<IntelType, number>> = {decision: 1, advantage: 0.96, screen_impact: 0.9, help_commit: 0.85, superiority: 0.82, mismatch: 0.8, weak_side_focus: 0.74, switch: 0.7, open_shooter: 0.66, rotation: 0.6, closeout: 0.56, passing_window: 0.5, open_lane: 0.5, double_team: 0.48, empty_corner: 0.3, free_space: 0.3};
/** what a lesson looks at */
export const LESSONS: Record<string, {words: string[]; k: Partial<Record<IntelType, number>>}> = {
  spain: {words: ['spain', 'back screen', 'screen the big'], k: {screen_impact: 1.35, advantage: 0.85, decision: 1.1}},
  screen: {words: ['screen', 'pick', 'roll', 'hammer', 'flare', 'stagger'], k: {screen_impact: 1.25, advantage: 1.05, decision: 1.1}},
  help: {words: ['help', 'low man', 'tag', 'weak side'], k: {help_commit: 1.4, weak_side_focus: 1.35, open_shooter: 1.1, screen_impact: 0.8}},
  rotation: {words: ['rotation', 'x-out', 'closeout', 'one more', 'extra pass'], k: {rotation: 1.55, closeout: 1.5, help_commit: 1.15, open_shooter: 1.2, advantage: 0.85}},
  zone: {words: ['zone', 'overload', '2-3', 'gap'], k: {superiority: 1.4, open_lane: 1.35, open_shooter: 0.9, decision: 1.05}},
  iso: {words: ['iso', 'one on one', 'crossover', 'isolation'], k: {advantage: 1.35, help_commit: 1.15, decision: 1.2}},
  spacing: {words: ['spacing', 'space', 'corner'], k: {free_space: 2, empty_corner: 2, weak_side_focus: 1.3}},
};
export const lessonOf = (text: string): string | null => { const s = text.toLowerCase(); return LESSONS[s] ? s : (Object.entries(LESSONS).find(([, l]) => l.words.some((w) => s.includes(w)))?.[0] ?? null); };
const gev2 = (p: Play) => ((p as any).gev2 ?? {}) as {teaches?: string; target?: string; key?: string[]};
/** play seconds the author of the play calls its key moments */
export const keysOf = (p: Play): Record<string, number> => Object.fromEntries((gev2(p).key ?? []).map((k) => [k, ((p as any).marks ?? {})[k] as number]).filter(([, t]) => t !== undefined));
export const weightOf = (e: IntelEvent, lesson: string | null, key: Record<string, number> = {}) => {
  if (e.type === 'passing_window' && !e.actual) return 0;
  const hit = Object.entries(key).some(([k, t]) => Math.abs(t - e.t0) < 0.45 && (e.type === 'decision' ? k.includes('DECISION') : e.type === 'screen_impact' ? /SCREEN|HAMMER|PICK/.test(k) : e.type === 'help_commit' ? /HELP|TAG/.test(k) : e.type === 'advantage' ? k === 'ADVANTAGE' : false));
  return (BASE[e.type] ?? 0) * (0.5 + 0.5 * e.score) * (lesson ? LESSONS[lesson].k[e.type] ?? 1 : 1) * (hit ? 1.12 : 1);
};

/** clip seconds a graphic needs: with a word it must be readable for 0.9 s after it has appeared */
const IN = 0.36, OUT = 0.26;
export const lifeOf = (min: number, word: boolean) => (word ? Math.max(min, IN + TIMING.read + OUT) : min + 0.2);
const SLOW = 0.4;

/** the events that tell the story, in play order */
export const choose = (intel: Intel, o: {lesson: string | null; ideas: number; from: number; to: number; beats?: string[]; key?: Record<string, number>}): IntelEvent[] => {
  if (o.beats) return o.beats.map((b) => { const e = intel.events.find((q) => q.id === b) ?? intel.events.find((q) => q.type === b && q.t0 >= o.from); if (!e) throw new Error(`gev2 director: no event "${b}" in ${intel.play}`); return e; }).sort((a, b) => a.t0 - b.t0);
  // everything after the first beaten defender follows from him
  const first = intel.events.find((e) => e.type === 'advantage' && e.t0 >= o.from);
  const C = intel.events.filter((e) => e.t0 >= o.from && e.t0 <= o.to && effectFor(e)).map((e) => ({e, w: weightOf(e, o.lesson, o.key) * (!o.lesson && e === first ? 1.1 : 1)})).filter((q) => q.w > 0.3).sort((a, b) => b.w - a.w || a.e.t0 - b.e.t0);
  const S: IntelEvent[] = [];
  for (const {e} of C) {
    if (S.length >= o.ideas) break;
    // ideas closer than 0.4 s fight for the same moment, the same kind twice is a repetition (screens may come twice: that is what a play is)
    if (S.some((q) => Math.abs(q.t0 - e.t0) < 0.4)) continue;
    if (S.filter((q) => q.type === e.type).length >= (e.type === 'screen_impact' ? 2 : 1)) continue;
    S.push(e);
  }
  return S.sort((a, b) => a.t0 - b.t0);
};

export const direct = (play: Play, intel: Intel, o: DirectOpt = {}): Directed => {
  const lesson = o.lesson === 'auto' ? lessonOf(`${(play as any).concept ?? ''} ${gev2(play).target ?? ''}`) : o.lesson ? lessonOf(o.lesson) : null, max = o.max ?? 2, words = o.words !== false, shot = shotOf(play), end = Math.min(play.duration, o.to ?? (shot ? shot.t1 + 0.3 : play.duration));
  const story = choose(intel, {lesson, ideas: o.ideas ?? 3, from: o.from ?? 0, to: Math.min(end, shot?.t0 ?? end), beats: o.beats, key: keysOf(play)});
  const from = o.from ?? Math.max(0, (story[0]?.t0 ?? 1) - 0.7), T = new Timeline(from), beats: Omit<Beat, 'see'>[] = [];
  let items: Items = join();
  const tag = (q: Partial<Items>, beat: string): Items => { const j = join(q); for (const l of [j.floor, j.fx, j.labels, j.calm]) for (const i of l) (i as any).beat = beat; return j; };
  story.forEach((e, i) => {
    const E = effectFor(e)!, next = story[i + 1]?.t0 ?? end, has = words && !!E.build(e, {clip: [0, 1], play, intel, words}).labels?.length;
    const last = T.t, at = Math.max(last, Math.min(e.t0 + (e.type === 'decision' ? 0.02 : 0), end));
    let a: number, b: number, frozen = false;
    if (E.frozen && o.freeze !== false) {
      // Freeze & Explain: a short slow-down, one idea, a ramp back
      T.run(Math.max(last, at - 0.16)).run(at, 0.5);
      const n = e.type === 'decision' ? optionsOf(e, () => null).options.length : 0, need = n ? n * TIMING.step + 0.35 + 0.3 + TIMING.read : lifeOf(E.min, has);
      a = T.c;
      frozen = true;
      T.hold(need);
      b = T.c;
      T.run(at + 0.12, 0.5);
    } else {
      T.run(at);
      a = T.c;
      // true as long as the event lasts, and it leaves before the next idea
      const need = lifeOf(E.min, has), P = Math.max(0.05, Math.min(next - at - (story[i + 1] && effectFor(story[i + 1])!.frozen ? 0.16 : 0), Math.max(0.3, e.t1 + 0.3 - at))), v = Math.max(SLOW, Math.min(1, P / need));
      const short = need - P / v;
      if (short > 0.05 && o.freeze !== false) { T.run(at + Math.min(0.12, P * 0.4), v).hold(short); frozen = short > 0.4; }
      T.run(at + Math.min(P, need * v), v);
      b = Math.max(T.c, a + 0.3);
    }
    const id = `${i + 1}-${E.name}`, clip: [number, number] = [round(a), round(b)];
    items = join(items, tag(E.build(e, {clip, play, intel, words, frozen: E.frozen && frozen}), id), tag({calm: calmFor(E, e, {clip, play, intel})}, id));
    beats.push({id, clip, t: [round(at), round(T.t)], kind: e.type, players: e.players, text: labelOf(items, id) ?? e.short, detail: e.text, frozen, effect: E.name, event: e.id});
  });
  T.run(end);
  const time = T.keys, dur = round(T.c), at = (t: number) => clipAt(time, t);

  // setup and payoff: no words, the eye only follows the man with the ball
  if (beats.length && beats[0].clip[0] > 0.3) beats.unshift({id: '0-setup', clip: [0, beats[0].clip[0]], t: [from, beats[0].t[0]], kind: 'setup', players: [], text: '', detail: gev2(play).teaches ?? '', frozen: false});
  const lastB = beats[beats.length - 1], c1 = lastB ? lastB.clip[1] : 0;
  if (dur - c1 > 0.4) {
    beats.push({id: `${beats.length}-payoff`, clip: [c1, dur], t: [lastB?.t[1] ?? from, end], kind: 'payoff', players: shot ? [shot.id] : [], text: '', detail: '', frozen: false, effect: 'ballTrail'});
    const id = beats[beats.length - 1].id, pass = ((play as any).ball as any[]).find((b) => b.type === 'pass' && b.t1 > (lastB?.t[0] ?? 0)), hero = pass?.to ?? shot?.id;
    // the ball writes its own way; the man who gets it writes his
    items = join(items, tag(effect('ballTrail').build(own([], 0, 9), {clip: [round(c1), dur], play, intel}), id));
    if (hero && pass && max > 1) { const r0 = Math.max(from, pass.t0 - 0.35), r1 = shot && shot.id === hero ? shot.t0 : pass.t1; const move = playerTravel(play, hero, r0, r1); if (move > 1) items = join(items, tag({floor: [{painter: 'bodyRoute', args: {id: hero, from: r0, to: r1}, clip: [round(c1), round(Math.min(dur, at(r1) + 0.5))], in: 0.2, out: 0.35}]}, id)); }
  }
  // ring under the ball holder, wherever the idea itself does not already draw him and there is room for a second overlay
  if (max > 1) for (const h of holders(play)) {
    const a = Math.max(from, h.from), b = Math.min(end, h.to);
    if (b - a < 0.15) continue;
    let free: [number, number][] = [[at(a), Math.max(at(a), at(b))]];
    for (const q of beats) if (q.kind !== 'setup' && (q.players.includes(h.player) || q.kind === 'payoff' || countAt(items, (q.clip[0] + q.clip[1]) / 2) >= max)) free = free.flatMap(([x, y]) => [[x, Math.min(y, q.clip[0] + 0.1)], [Math.max(x, q.clip[1] - 0.05), y]] as [number, number][]).filter(([x, y]) => y - x > 0.5);
    for (const [x, y] of free) items = join(items, tag({floor: [{painter: 'playerRing', args: {id: h.player, state: 'handler'}, clip: [round(x), round(y)], in: 0.2, out: 0.25}]}, 'hero'));
  }
  // for the camera, most important first (a narrow picture may leave out the last ones): the man with the ball, the one he chooses, the others of the idea
  const H = holders(play), see = (b: Omit<Beat, 'see'>, i: number): Beat['see'] => {
    const e = intel.events.find((q) => q.id === b.event), ball = H.find((h) => h.from <= b.t[0] + 0.01 && h.to > b.t[0])?.player, taken = e?.type === 'decision' ? String((e.geometry as any).taken).split(' ').pop() : undefined;
    const L = [b.kind === 'decision' ? ball : undefined, ...(e ? effectFor(e)!.cast(e) : b.kind === 'setup' ? beats[i + 1]?.players ?? [] : b.players), ball].filter(Boolean) as string[];
    return {players: [...new Set(taken && L.includes(taken) ? [L[0], taken, ...L] : L)], rim: b.kind === 'decision' || b.kind === 'payoff'};
  };
  return {...items, time, duration: dur, beats: beats.map((b, i) => ({...b, see: see(b, i)}))};
};
const labelOf = (q: Items, id: string) => { const l = q.labels.filter((x) => (x as any).beat === id); return l.length ? l[l.length - 1].text : null; };
/** who has the ball, from when to when; dribble and gather of the same man are one interval (a ring that fades in between would blink) */
export const holders = (play: Play) => ((play as any).ball as any[]).filter((q) => q.type === 'hold' || q.type === 'dribble').sort((a, b) => a.from - b.from).reduce<{player: string; from: number; to: number}[]>((l, h) => { const p = l[l.length - 1]; if (p && p.player === h.player && h.from - p.to < 0.12) p.to = Math.max(p.to, h.to); else l.push({player: h.player, from: h.from, to: h.to}); return l; }, []);
const playerTravel = (play: Play, id: string, t0: number, t1: number) => { const k = ((play as any).tracks[id] as number[][]).filter((q) => q[0] >= t0 && q[0] <= t1); return k.reduce((s, q, i) => (i ? s + Math.hypot(q[1] - k[i - 1][1], q[2] - k[i - 1][2]) : 0), 0); };
/** overlays at a clip second: everything of one beat is one idea; calm and words belong to their idea */
export const countAt = (q: Items, c: number, edge = 0.27) => new Set([...q.floor, ...q.fx].filter((i) => i.clip && c > i.clip[0] + 0.02 && c < i.clip[1] - edge).map((i) => ((i as any).beat === undefined ? JSON.stringify(i) : `${(i as any).beat}${(i as any).beat.includes('payoff') ? ((i as any).painter ?? (i as any).fx) : ''}`))).size;
