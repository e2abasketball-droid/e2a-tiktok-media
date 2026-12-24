// E2A Graphics Engine V2.1: THE LINE CODE. One table says what a line on the floor or in the air means; painters.ts and air.ts read it, vfx.test.ts
// checks that no other file invents a dash, lintLines() checks the data of a piece. Pure (no DOM, no three.js).
//   distance = thin rule with an end cap at each ring, the figure in its middle or beside it      pass = the ONLY dashed line, gold, from the ball to the hands
//   run      = whole line, what a body has ALREADY run                                            future = hollow outline that fills while he runs it
//   screen   = one short bar at the contact                                                       shot = thin whole gold arc that goes out with the net
import type {Anim} from '../anim';
import type {V2} from './geom.ts';
import {clamp, dist, groundAt, lerp2, markOf, toLine} from './geom.ts';

export type Kind = 'distance' | 'pass' | 'run' | 'future' | 'screen' | 'shot';
export type Line = {says: string; /** core in metres, before the weight of the profile */ w: number; dash?: [number, number]; /** how a line ends */ end: 'caps' | 'arrow' | 'none'; a: number; glow: number};
export const LINES: Record<Kind, Line> = {
  distance: {says: 'how far two players are from each other now', w: 0.034, end: 'caps', a: 0.96, glow: 0.15},
  pass: {says: 'the ball goes from hands to hands', w: 0.075, dash: [0.34, 0.24], end: 'arrow', a: 1, glow: 0.45},
  run: {says: 'the way a body has already run', w: 0.085, end: 'arrow', a: 1, glow: 0.4},
  future: {says: 'the way he is going to run', w: 0.02, end: 'arrow', a: 0.62, glow: 0},
  screen: {says: 'a screen, where it hits', w: 0.12, end: 'none', a: 1, glow: 0.4},
  shot: {says: 'the way of a shot', w: 0.034, end: 'none', a: 0.8, glow: 0.4},
};
/** limits of the code, all in metres and seconds */
export const LIMIT = {/** gap between a figure and its line */ figure: 0.6, /** a whole line may lead the hips by the length of a shoe, not more */ toe: 0.35, /** half length of an end cap */ cap: 0.17, /** half of a screen */ screen: 0.55, /** a line ends here from the hips: outside of the ring */ ring: 0.62,
  /** seconds after the make in which a shot arc has gone */ shot: 0.25, /** a drawn pass passes the ring at least so many px of a 1080 px wide picture away, or it is read as a shot */ shotPx: 90, /** cap height of a word on a 1080 px wide picture (18.7 px on a phone of 360 px) */ px: 56, /** light and colour that calm may take away; seconds of its ramps */ calm: 0.35, ramp: 0.5, /** a replay plays at this share of real speed or slower */ replay: 0.5};

/** the two pictures of V2.1 on the same play. social = one big idea for a phone; tactical = thinner, calmer, two graphics, both shirt numbers on a long distance */
export type ProfileName = 'social' | 'tactical';
export type Profile = {/** all line widths */ weight: number; /** light around the lines */ glow: number; /** light on the floor under a ring */ pool: number; /** smallest cap height of words and figures, px of 1080 */ px: number; /** graphics at the same time */ max: number; /** areas */ area: number};
export const PROFILES: Record<ProfileName, Profile> = {
  social: {weight: 1.12, glow: 0.5, pool: 0.75, px: 64, max: 1, area: 0.8},
  tactical: {weight: 1, glow: 0.3, pool: 0.5, px: 56, max: 2, area: 0.62},
};
const TACTICAL = new Set(['tacticalPro', 'tacticalStudio', 'hybridBroadcast', 'whiteLab']);
export const profileOf = (s: {look?: ProfileName; style?: unknown}): ProfileName => s.look ?? (typeof s.style === 'string' && TACTICAL.has(s.style) ? 'tactical' : 'social');
/** profile and shirt numbers of the world that is being drawn: written by VfxLayer.update right before its picture (several worlds can live at the same time) */
export const NOW: {name: ProfileName; p: Profile; num: (id: string) => string} = {name: 'social', p: PROFILES.social, num: (id) => id.replace(/\D/g, '')};

/** the side of a rule where no body stands in front of a figure: away from the end that is nearer to the camera. 1 = right in the picture, -1 = left */
export const freeSide = (a: V2, b: V2, rt: V2, dn: V2) => { const v: V2 = [b[0] - a[0], b[1] - a[1]]; return (v[0] * rt[0] + v[1] * rt[1]) * (v[0] * dn[0] + v[1] * dn[1]) > 0 ? -1 : 1; };
/** where the figure of a distance stands: in the middle of the rule (which opens for it) or, when the rule is too short, beside its middle. hw, hh = half size of the figure along the
 *  picture (rt = right, dn = down on the floor). Pure, the painter and the tests share it */
export const figureAt = (a: V2, b: V2, hw: number, hh: number, rt: V2, dn: V2, side = freeSide(a, b, rt, dn)): {at: V2; inside: boolean; /** half of the gap in the rule */ gap: number; /** from the rule to the nearest edge of the figure */ off: number} => {
  const L = dist(a, b) || 1e-6, u: V2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n: V2 = [-u[1], u[0]], on = (v: V2, w: V2) => Math.abs(v[0] * w[0] + v[1] * w[1]);
  const half = (v: V2) => Math.min(hw / Math.max(1e-6, on(v, rt)), hh / Math.max(1e-6, on(v, dn))), gap = half(u) + 0.14, m = lerp2(a, b, 0.5);
  if (L / 2 - LIMIT.ring - gap > 0.45) {
    // the body that stands nearer to the camera hides the wood behind him: the figure slides along the rule until it is clear of his shoulders (continuous, it never jumps)
    const s = Math.min(L - LIMIT.ring - gap, Math.max(L / 2, (hw + 0.42) / Math.max(1e-3, on(u, rt)))), k = u[0] * dn[0] + u[1] * dn[1] > 0 ? L - s : s;
    return {at: [a[0] + u[0] * k, a[1] + u[1] * k], inside: true, gap, off: 0};
  }
  // down and to one side: in front of the bodies, never flips while the line turns a little
  const d: V2 = [dn[0] * 0.8 + rt[0] * 0.6 * side, dn[1] * 0.8 + rt[1] * 0.6 * side], s = n[0] * d[0] + n[1] * d[1] >= 0 ? 1 : -1, across = hw * on(n, rt) + hh * on(n, dn), off = 0.3, k = (across + off) * s;
  return {at: [m[0] + n[0] * k, m[1] + n[1] * k], inside: false, gap: 0, off};
};
/** the one defender who has two men: nearest defender of two (or more) of these attackers. The honest picture of an overload when the numbers on the strong side are equal */
export const twoMen = (att: {id: string; p: V2}[], def: {id: string; p: V2}[]): {d: string; men: string[]; far: number} | null => {
  const of: Record<string, {id: string; d: number}[]> = {};
  for (const o of att) { const q = def.map((x) => ({id: x.id, d: dist(x.p, o.p)})).sort((x, y) => x.d - y.d)[0]; if (q) (of[q.id] ??= []).push({id: o.id, d: q.d}); }
  const best = Object.entries(of).filter(([, m]) => m.length > 1).map(([d, m]) => ({d, men: m.sort((x, y) => x.d - y.d).slice(0, 2).map((x) => x.id), far: m[Math.min(1, m.length - 1)].d})).sort((x, y) => y.far - x.far)[0];
  return best ?? null;
};

// ---------------------------------------------------------------- the lint: one rule per line of the table
export type LineFinding = {level: 'FAIL' | 'WARN'; /** seconds of the shot */ t: number; rule: string; text: string};
type Item = {painter?: string; fx?: string; args?: any; clip?: [number, number]; t0?: number | string; t1?: number | string; beat?: string};
type Shot = {duration?: number; look?: ProfileName; style?: unknown; floor?: Item[]; fx?: Item[]; labels?: {text: string; px?: number; minPx?: number; clip?: [number, number]}[]; calm?: {k?: number; in?: number; out?: number; clip?: [number, number]}[]; time?: [number, number][]};
/** things that are not one of the graphics the eye has to follow: a ring that only says who, the light behind a real ball, words of the hall */
const SILENT = new Set(['playerRing', 'trail', 'ballTrail', 'glow', 'worldType', 'worldTypeFloor', 'floorWord']);
const DIST = new Set(['chase', 'closeoutDistance']);
/** where: ground point of a player at a play second (tracks of the play or the baked bodies); time: clip second -> play second */
export const lintLines = (s: Shot, o: {where?: (id: string, t: number) => V2 | null; time?: (clip: number) => number; marks?: Record<string, number>} = {}): LineFinding[] => {
  const out: LineFinding[] = [], add = (level: LineFinding['level'], t: number, rule: string, text: string) => out.push({level, t: Math.round(t * 100) / 100, rule, text}), P = PROFILES[profileOf(s)], end = s.duration ?? 5;
  const life = (i: Item): [number, number] => i.clip ?? [0, end], over = (a: Item, b: Item) => Math.min(life(a)[1], life(b)[1]) - Math.max(life(a)[0], life(b)[0]), F = s.floor ?? [], X = s.fx ?? [], at = (id: string, c: number) => o.where?.(id, o.time?.(c) ?? c) ?? null;
  for (const i of [...F, ...X]) {
    const a = i.args ?? {}, n = i.painter ?? i.fx ?? '', [t0, t1] = life(i);
    if (a.dash && n !== 'pass' && n !== 'zone' && n !== 'route') add('FAIL', t0, 'pass', `${n}: a dash is only for a pass (lines.ts)`);
    if (n === 'bodyRoute' && (a.lead ?? 0) > 0.12) add('FAIL', t0, 'future', `bodyRoute ${a.id}: a whole line ${a.lead} s ahead of the body; use ghostRoute`);
    if (n === 'passArc' && Array.isArray(a.from) && !a.ball) add('WARN', t0, 'pass', 'passArc from a typed point: name the passer, then it starts at the ball that is drawn');
    if (DIST.has(n) && a.at && o.where) {
      // the figure of a distance stands at its line for its whole life
      let far = 0;
      for (let k = 0; k <= 6; k++) { const c = t0 + ((t1 - t0) * k) / 6, d = at(a.d, c), q = at(a.o, c); if (d && q) far = Math.max(far, toLine(a.at, d, q).d - (a.size ?? 0.5) / 2); }
      if (far > LIMIT.figure) add('FAIL', t0, 'distance', `${n} ${a.d}-${a.o}: the figure stands ${far.toFixed(1)} m from its line (at most ${LIMIT.figure}); leave out "at"`);
    }
  }
  // one receiver, one measured defender at a time (disc and figure say the same thing)
  for (const r of F.filter((i) => i.painter === 'room')) for (const c of F.filter((i) => DIST.has(i.painter ?? ''))) if (r.args?.id === c.args?.o && r.args?.by !== c.args?.d && over(r, c) > 0.1) add('FAIL', Math.max(life(r)[0], life(c)[0]), 'distance', `the disc of ${r.args.id} is measured to ${r.args.by ?? 'the nearest defender'}, the figure beside it to ${c.args.d}`);
  // how many graphics: everything of one beat is one idea
  const G = [...F, ...X].filter((i) => !SILENT.has(i.painter ?? i.fx ?? '')), T = [...new Set(G.flatMap((i) => [life(i)[0] + 0.001]))];
  for (const t of T) { const on = G.filter((i) => t >= life(i)[0] && t < life(i)[1] - 0.27), n = new Set(on.map((i, k) => i.beat ?? `${i.painter ?? i.fx}${k}`)).size; if (n > 2) { add('FAIL', t, 'amount', `${n} graphics at once: ${on.map((i) => i.painter ?? i.fx).join(', ')}`); break; } if (n > P.max && P.max === 1) { add('WARN', t, 'amount', `${n} graphics at once in the social profile (one idea): ${on.map((i) => i.painter ?? i.fx).join(', ')}`); break; } }
  for (const l of s.labels ?? []) if (l.px !== undefined && l.px < LIMIT.px && l.minPx === undefined) add('WARN', l.clip?.[0] ?? 0, 'words', `"${l.text}" asks for ${l.px} px, the engine draws at least ${LIMIT.px}`);
  for (const c of s.calm ?? []) if (Math.min(c.in ?? LIMIT.ramp, c.out ?? LIMIT.ramp) < LIMIT.ramp - 1e-6) add('WARN', c.clip?.[0] ?? 0, 'light', `calm ramps of ${Math.min(c.in ?? LIMIT.ramp, c.out ?? LIMIT.ramp)} s: the engine takes ${LIMIT.ramp} s, or the light pumps`);
  // a word of the recap belongs to the man who does it
  for (const i of F.filter((q) => q.painter === 'lessonSteps')) for (const q of (i.args?.steps ?? []) as any[]) if (q.word && q.at && o.where) {
    const t = markOf(o.marks, q.to), me = o.where(q.id, t), them = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'].filter((k) => k !== q.id).map((k) => ({k, p: o.where!(k, t)})).filter((k) => k.p);
    if (me) { const near = them.sort((x, y) => dist(x.p!, q.at) - dist(y.p!, q.at))[0]; if (near && dist(near.p!, q.at) < dist(me, q.at)) add('FAIL', life(i)[0], 'words', `"${q.word}" stands beside ${near.k}, but ${q.id} does it; leave out "at"`); }
  }
  // an overload that rings as many defenders as attackers shows no advantage
  for (const i of F.filter((q) => q.painter === 'superiority')) if (i.args?.all && (i.args.att?.length ?? 0) <= (i.args.def?.length ?? 0)) add('FAIL', life(i)[0], 'numbers', `${i.args.att.length} against ${i.args.def.length} marked: that is no overload`);
  return out;
};
/** ground point of a player of the baked bodies, for lintLines */
export const whereOf = (a: Anim | Record<string, number[][]>) => (id: string, t: number): V2 | null => {
  if ('players' in a && 'fps' in a) { const A = a as Anim; return A.players[id] ? groundAt(A, id, clamp(t, 0, A.duration)) : null; }
  const k = (a as Record<string, number[][]>)[id];
  if (!k?.length) return null;
  let i = 0;
  while (i < k.length - 2 && k[i + 1][0] <= t) i++;
  const p = k[i], q = k[i + 1] ?? p;
  return lerp2([p[1], p[2]], [q[1], q[2]], clamp((t - p[0]) / Math.max(1e-6, q[0] - p[0])));
};
