// E2A Graphics Engine V2 · editing layer: rules of an edit that a machine can check (docs/graphics-engine-v2/EDIT.md §1). Pure function.
// A clean list is not an approval: the eye and the owner decide.
import {read} from './design.ts';
import type {Cut} from './timeline.ts';
import {layout} from './timeline.ts';

type L = {type: string; t0?: number; t1?: number; args?: any};
type Word = {fx?: string; painter?: string; args?: any};
type E = {format?: string; fps?: number; shots: {duration?: number; fx?: Word[]; floor?: Word[]}[]; cuts?: Cut[]; layers?: L[]};
export type Finding = {level: 'FAIL' | 'WARN'; t: number; rule: string; text: string};
/** part of the frame a layer needs; two titles never share one */
export const ZONE: Record<string, 'top' | 'middle' | 'bottom' | 'full' | 'free'> = {hook: 'top', chapter: 'top', number: 'top', score: 'top', possession: 'top', advantage: 'top', options: 'top', stats: 'top', replay: 'top', decision: 'top',
  word: 'middle', player: 'bottom', lineup: 'bottom', heights: 'free', lower: 'bottom', subtitles: 'bottom', logo: 'full', closing: 'full', goldReveal: 'full', callout: 'free', speed: 'free', distance: 'free', shotClock: 'free', mark: 'free', pulse: 'free', track: 'free'};
/** layers that do not count as one of the two graphics the eye can follow */
const QUIET = new Set(['subtitles', 'mark', 'pulse', 'goldReveal', 'shade']);
const words = (l: L): string => { const a = l.args ?? {}; return [a.kicker, ...(a.lines ?? []), a.n, a.title, a.text, a.sub, a.line, a.label, ...(a.rows ?? []).map((r: any) => r.label)].filter((x) => typeof x === 'string').join(' '); };

export const lintEdit = (e: E, defaults: Record<string, number> = {}): Finding[] => {
  const out: Finding[] = [], fps = e.fps ?? 30, tl = layout(e.shots, e.cuts, fps, defaults), end = tl.total / fps, ls = (e.layers ?? []).map((l) => ({...l, a: l.t0 ?? 0, b: Math.min(end, l.t1 ?? end)}));
  const add = (level: Finding['level'], t: number, rule: string, text: string) => out.push({level, t: Number(t.toFixed(2)), rule, text});
  for (const l of ls) {
    if (l.b <= l.a || l.a >= end) { add('FAIL', l.a, 'time', `${l.type} never appears (${l.a}-${l.b} s, the piece ends at ${end.toFixed(2)} s)`); continue; }
    if (l.type === 'subtitles') { for (const q of l.args?.cues ?? []) { if (String(q.text).split('\n').length > 2 || String(q.text).length > 84) add('FAIL', q.t0, 'subtitle', `more than two lines: "${q.text}"`); if (q.t1 - q.t0 < 0.6) add('WARN', q.t0, 'subtitle', `on screen for ${(q.t1 - q.t0).toFixed(2)} s: "${q.text}"`); } continue; }
    const w = words(l), need = w && ZONE[l.type] !== 'full' && l.type !== 'pulse' ? read(w) : 0;
    if (need && l.b - l.a < need) add('WARN', l.a, 'reading', `${l.type} "${w.slice(0, 40)}" stands ${(l.b - l.a).toFixed(2)} s, needs ${need.toFixed(2)} s`);
    if (l.type === 'hook' && (l.args?.lines ?? []).length > 2) add('FAIL', l.a, 'hook', 'a hook has one or two lines');
    if (l.args?.error && !l.args?.why) add('FAIL', l.a, 'red', `${l.type}: red is for a defensive error; name it in args.why`);
  }
  const marks = [...new Set(ls.flatMap((l) => [l.a, l.b - 1e-4]))].sort((p, q) => p - q);
  let last = '';
  for (const t of marks) {
    const on = ls.filter((l) => t >= l.a - 1e-9 && t < l.b), g = on.filter((l) => !QUIET.has(l.type)), key = g.map((l) => l.type).join('+');
    if (g.length > 2 && key !== last) add('FAIL', t, 'two at a time', `${g.length} graphics at once: ${key}`);
    const z = g.filter((l) => ['top', 'middle', 'bottom'].includes(ZONE[l.type])).map((l) => ZONE[l.type]);
    if (new Set(z).size !== z.length && `z${key}` !== last) add('FAIL', t, 'zone', `two texts in the same part of the frame: ${key}`);
    if (on.some((l) => l.type === 'subtitles' && (l.args?.cues ?? []).some((q: any) => t >= q.t0 && t < q.t1)) && g.some((l) => ZONE[l.type] === 'bottom')) add('FAIL', t, 'zone', `subtitle under ${g.find((l) => ZONE[l.type] === 'bottom')!.type}`);
    last = g.length > 2 ? key : `z${key}`;
  }
  tl.trans.forEach((t, i) => { const c = tl.trans[i + 2]; if (c && (c.from - t.from) / fps < 10) add('WARN', t.from / fps, 'cut', `three transitions within ten seconds (${t.type}, ${tl.trans[i + 1].type}, ${c.type}): use hard cuts between them`); });
  // World Type: one word in the hall per shot, short, and it is the headline
  e.shots.forEach((q, i) => {
    const w = [...(q.fx ?? []).filter((x) => x.fx === 'worldType'), ...(q.floor ?? []).filter((x) => x.painter === 'worldTypeFloor')], t0 = tl.slots[i].from / fps, most = e.format === 'learn' ? 14 : 8;
    if (w.length > 1) add('FAIL', t0, 'world', `${w.length} words in the world of shot ${i}, one is allowed`);
    for (const x of w) {
      const a = x.args ?? {}, from = t0 + (a.from ?? 0), to = Math.min(t0 + tl.slots[i].n / fps, t0 + (a.to ?? 1e9));
      for (const line of a.lines ?? [a.text ?? '']) if (String(line).length > most) add('WARN', from, 'world', `"${line}" has ${String(line).length} letters, at most ${most} stay large in this format`);
      const l = ls.find((k) => ['hook', 'chapter', 'word', 'number'].includes(k.type) && k.a < to && k.b > from);
      if (l) add('WARN', Math.max(from, l.a), 'world', `${l.type} beside World Type: the word in the hall is the headline`);
    }
  });
  const fl = tl.trans.filter((t) => t.type === 'freezeFlash');
  fl.forEach((t, i) => { if (i && (t.from - fl[i - 1].from) / fps < 3) add('WARN', t.from / fps, 'flash', 'two flashes within three seconds'); });
  return out;
};
