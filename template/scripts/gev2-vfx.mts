// E2A Graphics Engine V2, tactical effects from the command line (run from template/):
//   node --experimental-strip-types --no-warnings scripts/gev2-vfx.mts atlas <play> <out.json> [--names a,b] [--style signature] [--tier DEVELOPMENT] [--words 0]
//   node --experimental-strip-types --no-warnings scripts/gev2-vfx.mts direct <play> <out.json> [--lesson "..."] [--from 1.2] [--to 6] [--style s] [--tier t] [--no-freeze]
//   node --experimental-strip-types --no-warnings scripts/gev2-vfx.mts list
// The JSON is a Gev2Spec for scripts/gev2-clip.mjs. Atlas = one frame per effect in ONE browser session: 4 s slots, render it with --every 40 --range 26-...
import fs from 'node:fs';
import {effect, EFFECTS, effectFor, join, own} from '../src/gev2/vfx/catalogue.ts';
import type {Items} from '../src/gev2/vfx/catalogue.ts';
import {direct} from '../src/gev2/vfx/director.ts';

const [cmd, id, out, ...rest] = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = rest.indexOf(`--${n}`); return i < 0 ? d : rest[i + 1]; };
if (cmd === 'list') { for (const e of EFFECTS) console.log(`${e.name.padEnd(17)} ${e.role.padEnd(8)} ${e.purpose}`); process.exit(0); }
const read = (f: string) => JSON.parse(fs.readFileSync(f, 'utf8')), dir = 'tactical/plays/';
const play = read(`${dir}${id}.json`), intel = read(`${dir}${id}.intel.json`);
const base = {anim: `gev2/anim/${id}.anim.json`, play, style: opt('style', 'signature'), tier: opt('tier', 'DEVELOPMENT'), cast: 'a4',
  camera: [{at: 0, rig: {type: 'orbit', target: [0, 5.0, 1.0], dist: 13.5, pitch: 58, yaw: 14, fov: 42}}], ...(opt('cam') ? {camera: JSON.parse(opt('cam')!)} : {}), ...(opt('spec') ? JSON.parse(opt('spec')!) : {})};

if (cmd === 'atlas') {
  const AGE: Record<string, number> = {screenImpact: 0.34, decisionTree: 2.75, breakdownChain: 2.5, playerRing: 1.1, ballTrail: 1, shotArc: 1}, marks = play.marks as Record<string, number>;
  const names = opt('names')?.split(',') ?? EFFECTS.map((e) => e.name), best = (n: string) => intel.events.filter((e: any) => effectFor(e)?.name === n).sort((a: any, b: any) => b.score - a.score)[0];
  const hero = (Object.entries(marks).find(([k]) => k === 'roll.start') ?? ['x', 1])[1], O = ['O1', 'O2', 'O3', 'O4', 'O5'];
  const hand: Record<string, any> = {playerRing: own(['O1'], 0.6, 1.6, {state: 'handler'}), spot: own(['O1', 'O5'], 2.0, 3, {}), route: own([opt('hero', 'O5')!], hero, hero + 1.4), ghostRoute: own([opt('hero', 'O5')!], hero, hero + 1.7), spacingGrid: own(O, 0.4, 1.4), shotArc: own([], 0, 9), ballTrail: own([], 0, 9), rotationChain: best('rotationChain') ?? own(['X3'], 0, 9), mismatch: best('mismatch') ?? null};
  const ball = play.ball.find((b: any) => b.type === 'pass'), shot = play.ball.find((b: any) => b.type === 'shot' || b.type === 'layup');
  const when: Record<string, (e: any) => number> = {route: (e) => e.t1 - 0.35, shotArc: () => shot.t1 - 0.12, ballTrail: () => (ball.t0 + ball.t1) / 2 + 0.1, screenImpact: (e) => e.t0 + 0.3, helpCommit: (e) => Math.min(e.t1, e.t0 + 0.6), closeoutDistance: (e) => e.t0 + 0.35, passWindow: (e) => (e.t0 + e.t1) / 2, laneReveal: (e) => e.t0 + 0.3, advantagePulse: (e) => e.t0 + 0.35, superiority: (e) => e.t0 + 0.1, weakSide: (e) => e.t0 + 0.1};
  const L = names.map((n) => ({n, e: hand[n] !== undefined ? hand[n] : best(n)})).filter((q) => q.e).map((q) => ({...q, t: when[q.n]?.(q.e) ?? q.e.t0 + 0.1})).sort((a, b) => a.t - b.t);
  const time: number[][] = [];
  const S = L.map((q, i) => {
    const s = i * 4 + 2.6, age = AGE[q.n] ?? 1.3, clip: [number, number] = [s - age, i * 4 + 3.9];
    time.push([i * 4, q.t], [i * 4 + 3.9, q.t]);
    return effect(q.n).build(q.e, {clip, play, intel, frozen: true, words: opt('words') !== '0'});
  });
  const items: Items = join(...S);
  fs.writeFileSync(out, JSON.stringify({...base, ...items, fps: 10, duration: L.length * 4, time}));
  console.log(JSON.stringify({names: L.map((q) => q.n), every: 40, range: `26-${L.length * 40 - 1}`, missing: names.filter((n) => !L.some((q) => q.n === n))}));
} else if (cmd === 'direct') {
  const d = direct(play, intel, {lesson: opt('lesson'), from: opt('from') ? Number(opt('from')) : undefined, to: opt('to') ? Number(opt('to')) : undefined, freeze: !rest.includes('--no-freeze'), max: 2});
  fs.writeFileSync(out, JSON.stringify({...base, fps: 30, ...d}));
  console.log(JSON.stringify({duration: d.duration, time: d.time, beats: d.beats}, null, 1));
} else throw new Error('commands: atlas, direct, list');
