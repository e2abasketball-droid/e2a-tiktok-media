// E2A Innovation Lab Wave E integ3: which DEFENDERS each Visual Intelligence layer references, and when (play time).
// Mirrors what VI3D.tsx draws (same memoised timelines and stateAt fades): an entity counts as on screen while its alpha > 0.01.
// Used by tools/lab/camera/cut_planner.py --vi-subjects to frame the defenders the active VI layers talk about.
//
//   cd template && node --experimental-strip-types scripts/lab/vi-refs.mts PLAY.json OUT.json [--layers roles,closeout]
//        [--budget 2] [--hz 30]
// OUT: {play, hz, layers, budget, refs: {layer: {defenderId: [[t0, t1], ...]}}, any: {defenderId: [[t0, t1], ...]}}
import fs from 'node:fs';
import type {Play} from '../../src/tactical/play.ts';
import {stateAt, viTimeline} from '../../src/lab/vi/analytics.ts';
import type {VITimeline} from '../../src/lab/vi/analytics.ts';
import {budgetAt, budgetTrack, vi2Timeline} from '../../src/lab/vi/analytics2.ts';
import type {BudgetLayer} from '../../src/lab/vi/analytics2.ts';

const ALL: BudgetLayer[] = ['roles', 'closeout', 'advantage', 'rotations', 'pnr', 'shot', 'screen', 'attention'];
const ON = 0.01;

export const viRefs = (play: Play, layers: BudgetLayer[], budget?: number, hz = 30) => {
  const tl = viTimeline(play, hz);
  const tl2 = vi2Timeline(play, hz);
  const tl2v = tl2 as unknown as VITimeline;
  const bt = budget !== undefined ? budgetTrack(play, layers, budget, {}) : null;
  const n = Math.floor(play.duration * hz) + 1;
  const isDef = (id: string | undefined) => !!id && id.startsWith('X');
  // per layer, per defender: boolean per tick
  const on: Record<string, Record<string, boolean[]>> = {};
  const mark = (l: string, d: string | undefined, i: number) => {
    if (!isDef(d)) return;
    ((on[l] ??= {})[d!] ??= new Array(n).fill(false))[i] = true;
  };
  const trackKeys = (pref: string, src: VITimeline) => Object.keys(src.tracks).filter((k) => k.startsWith(pref));
  for (let i = 0; i < n; i++) {
    const t = i / hz;
    const allowed = bt ? new Set(budgetAt(bt, t).map((b) => b.layer)) : null;
    const tk = tl.ticks[Math.min(tl.n - 1, i)];
    for (const l of layers) {
      if (allowed && !allowed.has(l)) continue;
      if (l === 'roles' || l === 'attention') {
        for (const k of trackKeys(l === 'roles' ? 'role:' : 'attn:', tl)) {
          const st = stateAt(tl, k, t);
          if (st.alpha > ON && (l !== 'roles' || (st.state ?? st.last) !== 'on-ball')) mark(l, k.split(':')[1], i);
        }
      } else if (l === 'closeout') {
        const co = tk.closeout;
        if (co && stateAt(tl, `closeout:${co.defender}>${co.shooter}`, t).alpha > ON) mark(l, co.defender, i);
      } else if (l === 'advantage') {
        for (const k of [...trackKeys('late:', tl), ...trackKeys('committed:', tl)]) if (stateAt(tl, k, t).alpha > ON) mark(l, k.split(':')[1], i);
      } else if (l === 'rotations') {
        for (const k of trackKeys('rotmv:', tl2v)) {
          const d = k.split(':')[1];
          const rs = stateAt(tl, `role:${d}`, t);
          const role = rs.state ?? rs.last;
          if (stateAt(tl2v, k, t).alpha > ON && rs.alpha > ON && ['tag', 'x-out', 'help-the-helper'].includes(role ?? '')) mark(l, d, i);
        }
      } else if (l === 'pnr') {
        for (const r of tl2.pnr) if (r.coverage && r.screenerDef && stateAt(tl2v, `pnr:${r.screener}`, t, 0.2, 0.3).alpha > ON) { mark(l, r.screenerDef, i); mark(l, r.handlerDef, i); }
      } else if (l === 'screen') {
        for (const sc of tl2.screens) if (stateAt(tl2v, `screen:${sc.screener}>${sc.user}`, t, 0.15, 0.3).alpha > ON) mark(l, sc.userDef, i);
      } else if (l === 'shot') {
        if (tk.shot && stateAt(tl, `shot:${tk.shot.shooter}`, t).alpha > ON) mark(l, tk.shot.nearest, i);
      }
    }
  }
  const spans = (b: boolean[]) => {
    const out: [number, number][] = [];
    for (let i = 0; i < b.length; i++) if (b[i] && (i === 0 || !b[i - 1])) { let j = i; while (j + 1 < b.length && b[j + 1]) j++; out.push([+(i / hz).toFixed(4), +(j / hz).toFixed(4)]); }
    return out;
  };
  const refs: Record<string, Record<string, [number, number][]>> = {};
  const anyB: Record<string, boolean[]> = {};
  for (const [l, m] of Object.entries(on)) for (const [d, b] of Object.entries(m).sort()) {
    (refs[l] ??= {})[d] = spans(b);
    const a = (anyB[d] ??= new Array(n).fill(false));
    b.forEach((v, i) => { if (v) a[i] = true; });
  }
  const any = Object.fromEntries(Object.entries(anyB).sort().map(([d, b]) => [d, spans(b)]));
  return {play: (play as {id?: string}).id, hz, layers, budget: budget ?? null, refs, any};
};

const main = () => {
  const a = process.argv.slice(2);
  const opt = (k: string) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const [inp, out] = a.filter((x, i) => !x.startsWith('--') && !(i > 0 && a[i - 1].startsWith('--')));
  if (!inp || !out) { console.error('usage: vi-refs.mts PLAY.json OUT.json [--layers roles,closeout] [--budget 2] [--hz 30]'); process.exit(2); }
  const play = JSON.parse(fs.readFileSync(inp, 'utf8')) as Play;
  const layers = (opt('--layers')?.split(',').filter(Boolean) as BudgetLayer[] | undefined) ?? ALL;
  const b = opt('--budget');
  const res = viRefs(play, layers, b !== undefined ? Number(b) : undefined, Number(opt('--hz') ?? 30));
  fs.writeFileSync(out, JSON.stringify(res));
  console.log(JSON.stringify(res.any));
};
if (process.argv[1] && process.argv[1].endsWith('vi-refs.mts')) main();
