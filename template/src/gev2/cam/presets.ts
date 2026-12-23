// E2A Graphics Engine V2, cameras: PRESETS. (play, anim, params) -> CamKey3[] for the renderer. Every preset is a framing problem (who, which
// part of the body, how large, from which angles) solved by frameFor on the DRAWN bodies, plus a move. No preset has a fixed position.
import type {Play} from '../../tactical/play.ts';
import type {Intel} from '../intel.ts';
import type {FrameOpts, Framing, Need} from './frame.ts';
import {frameFor, freeSoon, rimMatters, whoMatters} from './frame.ts';
import type {CamKey3, Orbit, Path, V3} from './math.ts';
import {bake, clamp, deg, timeAt, viewOf} from './math.ts';
import {toCam} from '../../t3d/camera3d.ts';
import {PORTRAIT} from './rules.ts';
import type {MoveSpec} from './moves.ts';
import {blendPath, limitTurn, withMoves} from './moves.ts';
import type {AnimLite, Stage} from './stage.ts';
import {RIM, stageOf} from './stage.ts';

export type Role = 'tactical' | 'wide' | 'aerial' | 'action' | 'hero' | 'detail' | 'intro' | 'replay';
export type PresetParams = Partial<Omit<FrameOpts, 'need' | 'window'>> & {
  seconds?: number; time?: [number, number][];
  /** play second around which a detail or a replay is built (default: middle of the shot) */
  key?: number;
  /** extra moves on top of the framing */
  moves?: MoveSpec[]};
export type Made = {path: Path; keys: CamKey3[]; seconds: number; framing: Framing; /** what a person should know: players left out because they would be tiny, a view that is too narrow for this play */ hint?: string};
type Preset = {role: Role; about: string; opts: (s: Stage, p: PresetParams, t: (c: number) => number) => FrameOpts; moves?: MoveSpec[]; wrap?: (f: Framing, p: PresetParams) => Path;
  /** ranges of yaw that are framed one after the other when nobody gives a yaw: the best one is taken */ sides?: (s: Stage, p: PresetParams, t: (c: number) => number) => [number, number][]};

const mid = (p: PresetParams, t: (c: number) => number) => p.key ?? t((p.seconds ?? 4) / 2);
const live = (s: Stage, most: number, rim = true) => (t: number): Need => ({ids: whoMatters(s, t, {most}), ball: true, rim: rim && rimMatters(s, t)});
/** nearest opponent within `r` metres */
const guard = (s: Stage, id: string, t: number, r = 2.2) => { const me = s.body(id, t).hips; let b: string | null = null, d = r; for (const x of s.ids) if (s.team(x) !== s.team(id)) { const q = s.body(x, t).hips, e = Math.hypot(q[0] - me[0], q[1] - me[1]); if (e < d) { d = e; b = x; } } return b; };
/** court level: the man with the ball and the one who is on him. In the air the eye goes with the ball and finds the receiver; the passer may leave the picture */
const near = (s: Stage, rim = false) => (t: number): Need => {
  const h = s.holder(t), f = s.flight(t), last = [...s.flights].reverse().find((x) => x.t1 <= t + 0.02), next = s.flights.find((x) => x.t0 > t - 0.02);
  const id = f ? (f.type === 'pass' ? (t > f.t0 + 0.45 * (f.t1 - f.t0) ? f.to! : null) : f.from) : h ?? last?.to ?? last?.from ?? next?.from ?? s.ids[0], g = id && !(f && f.type === 'pass') ? guard(s, id, t) : null;
  return {ids: [id, g].filter((x): x is string => !!x), ball: true, rim: rim && rimMatters(s, t, 0.2, 0.3)};
};
/** the strongest contact near a play second (user, screener, defender) */
export const contactAt = (s: Stage, t: number) => [...s.events('screen_impact')].sort((a, b) => Math.abs(a.t0 - t) - Math.abs(b.t0 - t))[0];
const attacker = (s: Stage, t: number) => s.holder(t) ?? s.flight(t)?.to ?? s.flight(t)?.from ?? whoMatters(s, t)[0] ?? s.ids[0];
/** yaw of a camera that stands behind `id` on the line to the rim */
export const behindYaw = (s: Stage, id: string, t: number) => { const p = s.body(id, t).hips; return deg(Math.atan2(RIM[0] - p[0], p[1] - RIM[1])); };
const both = (a: number, b: number): [number, number][] => [[a, b], [-b, -a]];
/** V2.1, the ESSENTIAL PLAYERS of a tactical picture, strongest first: the ball, the man who becomes free (already 0.8 s before the ball or the help makes him free), the defender on the ball,
 *  who screens whom, who helps. The first `keep` stay whatever it costs in size; the others are left out when the bodies would get smaller than the floor of the preset */
export const essentialNow = (s: Stage, t: number, most = 6, lead = 0.8): {ids: string[]; keep: number} => {
  const free = freeSoon(s, t, lead), used = free.filter((x) => x.used).map((x) => x.id), live = whoMatters(s, t, {most: most + 2, lead: 0.5, tail: 0.2}), h = s.holder(t) ?? s.flight(t)?.from ?? live[0];
  const L = [h, ...used, ...live, ...free.map((x) => x.id)].filter((x, i, A): x is string => !!x && A.indexOf(x) === i).slice(0, most);
  return {ids: L, keep: Math.min(L.length, 1 + new Set(used.filter((x) => x !== h)).size)};
};
/** the basket belongs to a tactical picture while a shot is near */
const board = (s: Stage, most: number, lead = 0.8) => (t: number): Need => ({...essentialNow(s, t, most, lead), ball: true, rim: rimMatters(s, t, 0.5, 0.5)});
/** the man of a close shot: named, or the one who has the ball at the key moment (a finish: who finishes) */
const hero = (s: Stage, p: PresetParams, t: (c: number) => number) => p.ids?.[0] ?? attacker(s, mid(p, t));
const finisher = (s: Stage, k: number) => [...s.flights].filter((f) => f.type !== 'pass').sort((a, b) => Math.abs(a.t1 - k) - Math.abs(b.t1 - k))[0];

/** middle of the essential bodies in the frame (0 top .. 1 bottom). A player standing on the middle of the picture has half a screen of empty wood under him: his feet end
 *  at 60 %. A little under the middle the hall and the basket come into the picture and the feet end at 65 to 70 %, right above the line of the subtitles (72 to 77 %) */
export const AIM = {tactical: 0.52, low: 0.5};

export const PRESETS = {
  elevated: {role: 'tactical', about: 'main teaching view: basket up, follows who matters with a dead zone, two court references, players 15-26 % of the frame',
    opts: (s) => ({need: (t) => ({ids: whoMatters(s, t, {most: 5, lead: 0.3, tail: 0.12}), ball: true, rim: rimMatters(s, t, 0.35, 0.5)}), yaw: [-60, 60], pitch: [50, 65], like: {yaw: 0, pitch: 60, k: 0.7}, refs: 2, goal: 0.2, max: 0.26, min: 0.17, calm: [0.7, 1, 1.4], roam: 12, aim: AIM.tactical})},
  halfCourt: {role: 'wide', about: 'where are we: ten players, both corners, one still camera with a slow push',
    opts: (s, p, t) => { const S = p.seconds ?? 4, T = [0, 0.33, 0.66, 1].map((u) => t(u * S)); void T; return {need: () => ({ids: s.ids, ball: true, rim: true, fixed: true}), yaw: [-66, 66], pitch: [46, 62], fov: [36, 44], like: {yaw: 0, pitch: 54, k: 0.35}, refs: 3, goal: 0.12, max: 0.24, calm: S, safe: {l: 0.03, r: 0.03}, push: 0.05, aim: AIM.tactical}; }},
  aerial: {role: 'aerial', about: 'spacing and paths from above, almost a coach board, slow turn',
    opts: (s, p) => ({need: () => ({ids: s.ids, ball: true, fixed: true}), yaw: [-12, 12], pitch: [12, 24], fov: [36, 44], like: {yaw: 0, pitch: 16}, goal: 0.08, max: 0.2, calm: p.seconds ?? 4, drift: 8, safe: {t: 0.08, b: 0.16, l: 0.03, r: 0.03}, low: 8, high: 24, aim: 0.49})},
  sideline: {role: 'action', about: 'court level from the side, runs with the play like a dolly on rails',
    opts: (s) => ({need: near(s), yaw: [50, 90], pitch: [77, 84], fov: [30, 38], like: {yaw: 70, pitch: 80}, goal: 0.4, max: 0.52, min: 0.3, calm: [0.4, 0.6, 0.9], accel: 2, low: 0.9, high: 3.2, aim: AIM.low})},
  baseline: {role: 'hero', about: 'from behind the baseline beside the basket, the attack comes at us (reverse angle: mark it in the edit)',
    opts: (s) => ({need: near(s), yaw: [128, 165], pitch: [78, 84], fov: [32, 42], like: {yaw: 145, pitch: 81}, goal: 0.38, max: 0.52, min: 0.28, calm: [0.4, 0.6, 0.9], accel: 2, low: 0.7, high: 3, aim: AIM.low})},
  behindAttacker: {role: 'hero', about: 'over the shoulder of the attacker: what he sees, his defender and the rim',
    opts: (s, p, t) => { const k = mid(p, t), id = p.ids?.[0] ?? attacker(s, k), y = behindYaw(s, id, k); return {need: (x) => ({ids: [id, ...whoMatters(s, x, {most: 3}).filter((q) => s.team(q) !== s.team(id)).slice(0, 1)], ball: true, rim: true, fixed: true}), yaw: [y - 24, y + 24], pitch: [70, 80], fov: [36, 46], like: {yaw: y, pitch: 76}, goal: 0.36, max: 0.62, min: 0.2, calm: [0.7, 1.1, 1.6], accel: 1.2, low: 1.2, high: 5}; }},
  cover: {role: 'hero', about: 'first picture of a reel: the man with the ball and his defender in the lower two thirds, over their heads the free hall for a word that stands on the boards behind the baseline (World Type z: 1); from the side, so that the basket does not hang in the word',
    sides: (s, p, t) => { const k = mid(p, t), y = behindYaw(s, p.ids?.[0] ?? attacker(s, k), k); const side = (a: number, b: number): [number, number][] => ([[y + a, y + b], [y - b, y - a]] as [number, number][]).filter((r) => Math.abs((r[0] + r[1]) / 2) <= 45), near = side(23, 33);
      return near.length > 1 ? near : [...near, ...side(38, 48), ...side(53, 63), ...side(68, 78)]; },   // the boards behind the baseline stay behind the players, also when the ball starts on the wing
    opts: (s, p, t) => { const k = mid(p, t), id = p.ids?.[0] ?? attacker(s, k), g = p.ids?.[1] ?? guard(s, id, k, 3); return {need: () => ({ids: [id, g].filter((x): x is string => !!x), ball: true, rim: false, fixed: true}), pitch: [80, 82], fov: [38, 44], like: {pitch: 81}, goal: 0.44, max: 0.5, min: 0.3, calm: [1.1, 1.6], accel: 1.2, low: 1.2, high: 4, safe: {t: 0.18, b: 0.275, l: 0.07, r: 0.07}, aim: 0.55}; }},
  under: {role: 'hero', about: 'from the floor beside the basket support up to the ring: the face of the man who finishes, his hands and the net (a second angle: mark it with cam.allow: ["line", "flight"])',
    sides: () => [[146, 162], [-162, -146]],
    opts: (s, p, t) => { const id = p.ids?.[0] ?? attacker(s, mid(p, t)); return {need: () => ({ids: [id], ball: true, rim: true, fixed: true}), pitch: [96, 102], fov: [42, 48], like: {pitch: 100}, goal: 0.6, max: 0.8, min: 0.3, calm: [0.6, 1], accel: 2, low: 0.35, high: 1.8, safe: {t: 0.1, b: 0.1}}; }},
  alongPass: {role: 'hero', about: 'from behind the passer along the ball: passer in front, receiver and rim behind him; a long pass fits into a portrait frame',
    opts: (s, p, t) => { const k = mid(p, t), f = s.flights.filter((x) => x.type === 'pass').sort((a, b) => Math.abs(a.t0 - k) - Math.abs(b.t0 - k))[0], a = f?.from ?? attacker(s, k), b = f?.to ?? whoMatters(s, k).find((x) => x !== a) ?? a;
      const A = s.body(a, f?.t0 ?? k).hips, B = s.body(b, f?.t1 ?? k).hips, y = deg(Math.atan2(B[0] - A[0], A[1] - B[1])), done = f ? f.t0 + 0.35 : 1e9;
      return {need: (x) => ({ids: x < done ? [a, b] : [b, ...(x > (f?.t1 ?? 0) ? [guard(s, b, x, 1.6)].filter((q): q is string => !!q) : [])], ball: true, rim: true, fixed: true}), yaw: [y - 30, y + 30], pitch: [70, 82], fov: [28, 36, 44], like: {yaw: y, pitch: 77}, goal: 0.32, max: 0.55, min: 0.18, calm: [0.6, 1, 1.5], accel: 1.4, low: 0.9, high: 5}; }},
  screenDetail: {role: 'detail', about: 'the contact: screener and the defender who gets hit (and the user while he is near), half a frame tall',
    opts: (s, p, t) => { const e = contactAt(s, mid(p, t)), ids = p.ids ?? (e ? e.players.slice(0, 3) : whoMatters(s, mid(p, t), {most: 3})); return {need: () => ({ids, ball: false}), yaw: [-90, 90], pitch: [68, 80], fov: [30, 38], like: {pitch: 75}, goal: 0.52, max: 0.68, min: 0.4, calm: [0.6, 1, 1.5], accel: 1, push: 0.07, low: 0.8, safe: {t: 0.1, b: 0.2, l: 0.03, r: 0.03}, aim: AIM.low}; }, moves: [{move: 'handheld', amount: 0.7}]},
  feetDetail: {role: 'detail', about: 'feet and knees at floor level: set feet, top foot, first step',
    opts: (s, p, t) => { const k = mid(p, t), h = attacker(s, k), ids = p.ids ?? [h, guard(s, h, k, 3)].filter((x): x is string => !!x); return {need: () => ({ids, part: 'legs', ball: false, keep: 1}), yaw: [-90, 90], pitch: [80, 85], fov: [26, 34], like: {pitch: 83}, goal: 0.42, max: 0.62, min: 0.3, calm: [0.6, 1, 1.5], accel: 1, push: 0.06, low: 0.3, high: 1.4}; }, moves: [{move: 'handheld', amount: 0.6}]},
  ballDetail: {role: 'detail', about: 'hands and ball: pocket pass, release, protection of the dribble',
    opts: (s, p, t) => { const id = p.ids?.[0] ?? attacker(s, mid(p, t)); return {need: () => ({ids: [id], part: 'upper', ball: true, fixed: true}), yaw: [-90, 90], pitch: [68, 82], fov: [28, 34], like: {pitch: 76}, goal: 0.46, max: 0.6, min: 0.3, calm: [0.6, 1, 1.5], accel: 1, push: 0.06, low: 0.7}; }, moves: [{move: 'handheld', amount: 0.7}]},
  intro: {role: 'intro', about: 'cinematic opening: from low and far (or from the roof) in one crane move into the exact tactical frame',
    opts: (s) => ({need: live(s, 5), yaw: [-45, 45], pitch: [50, 62], like: {yaw: 0, pitch: 56, k: 0.8}, refs: 2, goal: 0.18, max: 0.24, min: 0.14, calm: [1.0, 1.5], aim: AIM.tactical}),
    wrap: (f, p) => { const S = f.seconds, e = f.path(S), sg = e.yaw >= 0 ? 1 : -1, high = (p.like?.pitch ?? 60) < 40; const from: Orbit = high ? {target: [0, 5.6, 0.6], dist: 17, pitch: 14, yaw: e.yaw + sg * 40, fov: 46} : {target: [0, 3.4, 1.9], dist: 14.5, pitch: 83, yaw: e.yaw + sg * 34, fov: 38}; return blendPath((c) => ({...from, yaw: from.yaw - sg * 3 * (c / S), dist: from.dist * (1 - 0.03 * (c / S))}), f.path, 0, S * 0.86); }},
  replay: {role: 'replay', about: 'the key moment again from another side: three-quarter view that walks slowly around the bodies',
    opts: (s, p, t) => { const k = mid(p, t); return {need: (x) => ({ids: whoMatters(s, clamp(x, k - 0.5, k + 0.5), {most: 3}), ball: true, rim: rimMatters(s, x), fixed: true}), yaw: [-80, 80], pitch: [66, 76], fov: [32, 40], like: {pitch: 71}, goal: 0.36, max: 0.56, min: 0.24, calm: [0.8, 1.2, 1.7], accel: 1, drift: 26, low: 0.9, aim: AIM.low}; }},
  // ---------------------------------------------------------------- V2.1 TACTICAL PROFESSIONAL: one main view, frontal and elevated, that hardly turns; three analytic variants. All show who becomes free
  tacticalMain: {role: 'tactical', about: 'V2.1 MAIN VIEW: from about half court, frontal to the basket, elevated, long lens, no turn: ball, screener, handler, helpers and the man who becomes free (0.8 s before it happens)',
    opts: (s) => ({need: board(s, 6), yaw: [-15, 15], pitch: [54, 64], fov: [28, 34], like: {yaw: 0, pitch: 59, k: 0.8}, refs: 2, goal: 0.21, max: 0.3, min: 0.14, calm: [1, 1.4, 2], aim: 0.55, safe: {t: 0.1, b: 0.16}, read: 1})},
  tacticalMainClose: {role: 'tactical', about: 'V2.1: the main view, nearer: the duel or the screen that is explained, the ball and the man who becomes free; everybody else is left out',
    opts: (s) => ({need: board(s, 4), yaw: [-25, 25], pitch: [58, 68], fov: [30, 36], like: {yaw: 0, pitch: 63, k: 0.6}, refs: 1, goal: 0.28, max: 0.38, min: 0.2, calm: [0.9, 1.3, 1.8], aim: 0.55, safe: {t: 0.1, b: 0.16}, read: 1})},
  tacticalWing: {role: 'tactical', about: 'V2.1: elevated from the wing, along the way of the pass: a play that is as wide as the court fits into a portrait picture, the ball near, the open man far; use it when the main view makes the players smaller than 14 %',
    sides: () => [[58, 80], [-80, -58]],
    opts: (s) => ({need: board(s, 6), pitch: [60, 70], fov: [30, 36], refs: 2, goal: 0.21, max: 0.34, min: 0.13, calm: [1, 1.4, 2], aim: 0.55, safe: {t: 0.1, b: 0.16}, read: 1})},
  tacticalLow: {role: 'tactical', about: 'V2.1: from the first rows, 25 to 55 degrees beside the action: the same players larger, who stands between whom; for contacts and closeouts',
    sides: () => [[25, 55], [-55, -25]],
    opts: (s) => ({need: board(s, 5), pitch: [70, 76], fov: [30, 38], refs: 1, goal: 0.27, max: 0.4, min: 0.16, calm: [0.9, 1.3, 1.8], aim: 0.55, safe: {t: 0.1, b: 0.16}, read: 1.2})},
  // ---------------------------------------------------------------- V2.1 CINEMATIC SOCIAL: close to the floor and to the players; push-in, handheld and slow motion are parameters (`moves`, `time`)
  socialLow: {role: 'action', about: 'V2.1: a hand above the floor, 35 to 75 degrees beside him: the duel seen from court level, both bodies apart from each other',
    sides: () => [[35, 75], [-75, -35]],
    opts: (s) => ({need: near(s, true), pitch: [86, 92], fov: [32, 40], goal: 0.44, max: 0.56, min: 0.3, calm: [0.6, 0.9, 1.3], accel: 1.6, low: 0.45, high: 1.5, aim: 0.53, safe: {t: 0.08, b: 0.14}, read: 1.2}), moves: [{move: 'handheld', amount: 0.5}]},
  socialTrack: {role: 'action', about: 'V2.1: runs with one player like a dolly beside the court, from the side: his whole body, his steps, the floor going by',
    sides: () => [[45, 100], [-100, -45]],
    opts: (s, p, t) => { const id = hero(s, p, t); return {need: (x) => ({ids: [id], ball: s.holder(x) === id, fixed: true}), pitch: [78, 88], fov: [30, 38], goal: 0.5, max: 0.62, min: 0.35, calm: [0.5, 0.8, 1.1], accel: 2, low: 0.7, high: 2.2, aim: 0.53, safe: {t: 0.08, b: 0.14, l: 0.12, r: 0.12}, read: 1}; }, moves: [{move: 'handheld', amount: 0.5}]},
  socialShoulder: {role: 'hero', about: 'V2.1: over the shoulder of the man with the ball, 20 to 40 degrees beside his back (straight behind him his body hides the ball): what he sees, his man, the basket',
    sides: (s, p, t) => { const k = mid(p, t), y = behindYaw(s, hero(s, p, t), k); return [[y + 20, y + 40], [y - 40, y - 20]]; },
    opts: (s, p, t) => { const id = hero(s, p, t); return {need: (x) => ({ids: [id, guard(s, id, x, 4)].filter((q): q is string => !!q), ball: true, rim: true, fixed: true}), pitch: [76, 84], fov: [38, 46], goal: 0.4, max: 0.6, min: 0.24, calm: [0.7, 1.1, 1.6], accel: 1.4, low: 1, high: 3, aim: 0.55, safe: {t: 0.07, b: 0.13}, read: 1.2}; }, moves: [{move: 'handheld', amount: 0.5}]},
  socialOrbit: {role: 'replay', about: 'V2.1: walks round the bodies of the key moment, slowly and evenly (at most 35 degrees per second); for slow motion or a stop',
    opts: (s, p, t) => { const k = mid(p, t), e = contactAt(s, k), ids = p.ids ?? (e && Math.abs(e.t0 - k) < 0.6 ? e.players.slice(0, 3) : near(s)(k).ids), S = p.seconds ?? 4; return {need: () => ({ids, ball: ids.includes(s.holder(k) ?? ''), fixed: true, keep: 3}), yaw: [-80, 80], pitch: [78, 86], fov: [32, 40], goal: 0.46, max: 0.6, min: 0.3, calm: [0.9, 1.3], accel: 1.4, drift: Math.min(70, 17 * S), low: 0.7, high: 2.6, aim: 0.53, safe: {t: 0.08, b: 0.14}, read: 1}; }},
  socialDribble: {role: 'detail', about: 'V2.1: hand, ball and feet of the dribble a hand above the floor, from the side of the ball',
    opts: (s, p, t) => { const id = hero(s, p, t); return {need: () => ({ids: [id], part: 'legs', ball: true, fixed: true}), yaw: [-100, 100], pitch: [84, 91], fov: [26, 34], goal: 0.46, max: 0.6, min: 0.3, calm: [0.5, 0.8, 1.2], accel: 1.6, push: 0.06, low: 0.3, high: 1.2, safe: {t: 0.08, b: 0.12, l: 0.1, r: 0.1}, read: 1}; }, moves: [{move: 'handheld', amount: 0.6}]},
  socialRim: {role: 'hero', about: 'V2.1: the finish from a low three-quarter side view that walks 20 degrees round him: last steps, take-off, hands, ring and net, nothing in front of them',
    sides: () => [[100, 118], [-118, -100], [58, 74], [-74, -58]],
    opts: (s, p, t) => { const f = finisher(s, p.key ?? t((p.seconds ?? 3) * 0.6)), id = p.ids?.[0] ?? f?.from ?? hero(s, p, t), up = (f?.t0 ?? 1e9) - 0.42; return {need: (x) => ({ids: [id], ball: true, rim: x > up, fixed: true}), pitch: [82, 88], fov: [36, 42], goal: 0.44, max: 0.56, min: 0.28, calm: [0.6, 0.9, 1.2], accel: 1.6, drift: -16, low: 0.6, high: 2.6, aim: 0.55, safe: {t: 0.08, b: 0.11, l: 0.06, r: 0.06}, read: 1.6}; }},
} satisfies Record<string, Preset>;
export type PresetName = keyof typeof PRESETS;

const clean = <T extends object>(o: T): Partial<T> => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined)) as Partial<T>;
/** camera of one shot with everything the edit and the validator want to know about it */
export const make = (name: PresetName, s: Stage, p: PresetParams = {}): Made => {
  const P = PRESETS[name] as Preset;
  if (!P) throw new Error(`gev2 camera: unknown preset "${name}" (known: ${Object.keys(PRESETS).join(', ')})`);
  const seconds = p.seconds ?? 4, time: [number, number][] = p.time ?? [[0, 0], [seconds, Math.min(s.duration, seconds)]], at = (c: number) => clamp(timeAt(time, c), 0, s.duration);
  const {moves, key, ids, ...over} = p, o = P.opts(s, {...p, seconds, time}, at);
  void key;
  const full: FrameOpts = {...o, ...(clean(over) as Partial<FrameOpts>), like: {...(o.like ?? {}), ...(p.like ?? {})}, seconds, time};
  if (ids && !['behindAttacker', 'cover', 'under', 'alongPass', 'screenDetail', 'feetDetail', 'ballDetail', 'socialTrack', 'socialShoulder', 'socialOrbit', 'socialDribble', 'socialRim'].includes(name)) { const n0 = o.need!; full.need = (t) => ({...n0(t), ids, fixed: true}); }
  // `rim`, `ball` and `points` said by hand are essential (or not) for the whole shot, whatever the preset thinks
  const by = clean({rim: p.rim, ball: p.ball, points: p.points}) as Partial<Need>;
  if (Object.keys(by).length && full.need) { const n1 = full.need; full.need = (t) => ({...n1(t), ...by}); }
  // side views exist on both sides of the court: take the better one (an explicit yaw decides)
  const sides: [number, number][] = p.yaw !== undefined ? [] : P.sides ? P.sides(s, {...p, seconds, time}, at) : name === 'sideline' || name === 'baseline' ? both(...(o.yaw as [number, number])) : [];
  const solve = (q: FrameOpts) => (sides.length ? sides.map((y) => frameFor(s, {...q, yaw: y, like: {...q.like, yaw: (y[0] + y[1]) / 2}})).reduce((a, b) => (b.score > a.score ? b : a)) : frameFor(s, q));
  let f = solve(full), hint = '';
  // V2.1, players at least `min` tall where the geometry allows it: whoever is smaller than that in the solved picture and may be left out is left out, then the camera comes nearer (twice at most)
  if (/^tactical[MWL]/.test(name) && full.need && !ids) {
    const gone = new Set<string>(), floor = full.min ?? 0.14, all = f;
    for (let turn = 0; turn < 2; turn++) {
      const H = new Map<string, {h: number; n: number; stay: boolean}>(), n = Math.max(6, Math.round(seconds / 0.15));
      for (let i = 0; i <= n; i++) { const c = (i / n) * seconds, t = at(c), q = f.need(c), v = viewOf(toCam(f.path(c)), full.aspect ?? PORTRAIT); q.ids.forEach((id, k) => { const Y = s.points(id, t).map((x) => v(x).y), w = H.get(id) ?? {h: 0, n: 0, stay: false}; w.h += Math.max(...Y) - Math.min(...Y); w.n++; w.stay ||= k < (q.keep ?? 1); H.set(id, w); }); }
      const small = [...H].filter(([id, w]) => !w.stay && !gone.has(id) && w.h / w.n < floor).map(([id]) => id);
      if (!small.length) break;
      const next = new Set([...gone, ...small]), n2 = full.need, g = solve({...full, need: (t) => { const q = n2(t); const L = q.ids.filter((id, k) => k < (q.keep ?? 1) || !next.has(id)); return {...q, ids: L}; }});
      if (g.mean < 1.04 * f.mean) break;                        // leaving them out does not make anybody larger: they stay
      small.forEach((id) => gone.add(id));
      f = g;
    }
    if (gone.size && f.mean < floor) { f = all; gone.clear(); }  // still too small without them: then nobody is left out
    if (gone.size) hint = `${[...gone].join(', ')} would be under ${Math.round(100 * floor)} % of the height: not kept in the picture on purpose`;
    if (f.mean < floor) hint += `${hint ? '; ' : ''}the players are ${Math.round(100 * f.mean)} % tall: this view is too narrow for a play of this width, try tacticalWing (bestTactical chooses)`;
  }
  const free = withMoves(P.wrap ? P.wrap(f, p) : f.path, seconds, [...(P.moves ?? []), ...(moves ?? [])], s, at);
  // V2.1 views never turn faster than the eye can follow without motion blur (a `whip` is asked for by name)
  const path = /^(tactical[MWL]|social)/.test(name) && !(moves ?? []).some((m) => m.move === 'whip') ? limitTurn(free, seconds, 35, p.fps ?? 30).path : free;
  return {path, keys: bake(path, seconds, p.fps ?? 30), seconds, framing: f, ...(hint ? {hint} : {})};
};
/** the main view when the play fits into it (players 14 % tall in the mean and the free man in the picture), otherwise the variant that shows them largest. Never close views: they leave people out */
export const bestTactical = (s: Stage, p: PresetParams = {}): Made & {name: PresetName} => {
  const main = {name: 'tacticalMain' as PresetName, ...make('tacticalMain', s, p)};
  if (main.framing.mean >= 0.14 && main.framing.smallest >= 0.1) return main;
  const L = (['tacticalWing', 'tacticalLow'] as PresetName[]).map((name) => ({name, ...make(name, s, p)}));
  const worth = (m: Made) => m.framing.mean + 0.5 * m.framing.smallest - 0.05 * m.framing.hidden;
  return [main, ...L].reduce((a, b) => (worth(b) > worth(a) + 0.02 ? b : a));
};
/** (play, anim, params) -> CamKey3[]: put it in `camera` of a Gev2Spec with the same `time` and `duration` */
export const preset = (name: PresetName, play: Play, anim: AnimLite, p: PresetParams = {}, intel?: Intel): CamKey3[] => make(name, stageOf(play, anim, intel), p).keys;
type Fn = (play: Play, anim: AnimLite, p?: PresetParams, intel?: Intel) => CamKey3[];
const fn = (n: PresetName): Fn => (play, anim, p, intel) => preset(n, play, anim, p, intel);
export const elevatedTactical = fn('elevated'), halfCourt = fn('halfCourt'), aerial = fn('aerial'), sideline = fn('sideline'), baseline = fn('baseline'), behindAttacker = fn('behindAttacker'), alongPass = fn('alongPass'), screenDetail = fn('screenDetail'), feetDetail = fn('feetDetail'),
  ballDetail = fn('ballDetail'), tacticalMain = fn('tacticalMain'), tacticalMainClose = fn('tacticalMainClose'), tacticalWing = fn('tacticalWing'), tacticalLow = fn('tacticalLow'), socialLow = fn('socialLow'), socialTrack = fn('socialTrack'),
  socialShoulder = fn('socialShoulder'), socialOrbit = fn('socialOrbit'), socialDribble = fn('socialDribble'), socialRim = fn('socialRim'), cinematicIntro = fn('intro'), replayView = fn('replay');
export type {V3};
