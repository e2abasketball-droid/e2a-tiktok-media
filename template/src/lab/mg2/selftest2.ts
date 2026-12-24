// Self-test for MG2 (no rendering): props schema of every component + deterministic frame checks of the pure maths behind them.
//   cd template && npx esbuild src/lab/mg2/selftest2.ts --bundle --platform=node --outfile=/tmp/lab/mg2/selftest2.cjs --log-level=error \
//     --loader:.png=empty --loader:.woff2=empty && node /tmp/lab/mg2/selftest2.cjs
// Static source checks (font size floor for 360x640 legibility, palette) read the .tsx files from disk: run from template/.
import * as fs from 'fs';
import * as path from 'path';
import * as M from './index';
import {FreezeWrap, FREEZE_MAX_PUSH} from '../mg/tactical';
import {TwoReadsIntro} from '../mg/intros';
import {MG} from '../mg/core';
import {MG2_ITEMS, MG2_STARTS, MG2_TOTAL, itemFrames, specName} from './gallery2';
import {MG2_SPECS, validateProps} from './specs';
import type {Pt} from './core2';

let fails = 0, n = 0;
const ok = (name: string, cond: boolean, info = '') => { n++; console.log(`${cond ? 'PASS' : 'FAIL'} ${name} ${info}`); if (!cond) fails++; };
const near = (a: number, b: number, e = 1e-6) => Math.abs(a - b) <= e;

// ------------------------------------------------------------------ schema
const exported: Record<string, unknown> = {...M, FreezeWrap, TwoReadsIntro};
const missing = MG2_SPECS.filter((s) => typeof exported[s.name] !== 'function').map((s) => s.name);
ok('every spec has an exported React component', missing.length === 0, missing.join(','));
ok('31 components (29 new/extend + 2 improved)', MG2_SPECS.length === 31, `${MG2_SPECS.length}`);
ok('spec names unique', new Set(MG2_SPECS.map((s) => s.name)).size === MG2_SPECS.length);
const covered = MG2_ITEMS.map((i) => specName(i.name));
ok('gallery shows every spec exactly once', MG2_SPECS.every((s) => covered.filter((c) => c === s.name).length === 1) && covered.length === MG2_SPECS.length,
  MG2_SPECS.filter((s) => !covered.includes(s.name)).map((s) => s.name).join(','));
let schemaErr: string[] = [];
MG2_ITEMS.forEach((it) => { schemaErr = schemaErr.concat(validateProps(specName(it.name), it.props)); });
ok('all gallery demo props valid against the schema', schemaErr.length === 0, schemaErr.slice(0, 5).join(' | '));
ok('schema rejects a missing required prop', validateProps('PassLine', {from: [0, 0]}).length > 0);
ok('schema rejects a wrong type / unknown prop', validateProps('ScreenPulse', {beats: 'x'}).length > 0 && validateProps('ScreenPulse', {foo: 1}).length > 0);
ok('schema accepts keyframe tracks', validateProps('PlayerHighlight', {at: [{t: 0, p: [1, 2]}, {t: 1, p: [3, 4]}]}).length === 0);
ok('gallery length 60-100 s', MG2_TOTAL / 30 >= 60 && MG2_TOTAL / 30 <= 100, `${(MG2_TOTAL / 30).toFixed(1)} s`);
ok('multi-render components flagged (not for live 3D)', ['PlayerIsolation', 'GhostCompare', 'SlowMoTreatment', 'DepthOfField'].every((nm) => MG2_SPECS.find((s) => s.name === nm)?.multiRender));

// ------------------------------------------------------------------ tracks
const K = [{t: 0, p: [0, 0] as Pt}, {t: 1, p: [100, 50] as Pt}];
ok('track keyframes interpolate', M.ptAt(K, 0.5).join() === '50,25');
ok('track clamps outside the keys', M.ptAt(K, -1).join() === '0,0' && M.ptAt(K, 9).join() === '100,50');
ok('function / static tracks', M.ptAt((t) => [t, 2 * t], 3).join() === '3,6' && M.ptAt([7, 8], 5).join() === '7,8');
ok('keysOf serialises a function track', M.keysOf((t) => [t * 10, 0], 0, 1, 0.25).length === 5);

// ------------------------------------------------------------------ geometry
const lc = M.laneCheck([0, 0], [1000, 0], [[500, 30]], 60);
ok('lane blocked by a defender inside the corridor', !lc.clear && lc.blocker === 0 && near(lc.minGap, 30));
ok('lane clear when the defender is outside', M.laneCheck([0, 0], [1000, 0], [[500, 90]], 60).clear);
ok('defender guarding the passer does not block', M.laneCheck([0, 0], [1000, 0], [[20, 5]], 60).clear);
const a3 = M.arcPoints3D([0, 6, 2.2], [0, 1.575, 3.05], 4.4, 40);
const zmax = Math.max(...a3.map((q) => q[2]));
ok('3D arc starts / ends at the given points', near(a3[0][2], 2.2) && near(a3[40][2], 3.05) && near(a3[40][1], 1.575));
ok('3D arc apex = apexZ', near(zmax, 4.4, 0.02), zmax.toFixed(3));
const a2 = M.arcPoints2D([0, 500], [400, 500], 100, 20);
ok('2D arc endpoints + lift', a2[0].join() === '0,500' && a2[20].join() === '400,500' && near(Math.min(...a2.map((q) => q[1])), 400, 1));
ok('polyAt midpoint', M.polyAt([[0, 0], [100, 0]], 0.5).join() === '50,0');
const zone: Pt[] = [[0, 0], [10, 0], [10, 10], [0, 10]];
ok('point in polygon', M.inPolygon([5, 5], zone) && !M.inPolygon([15, 5], zone));
const cz = M.countInZone(MG2_ITEMS.find((i) => i.name === 'NumbersAdvantage')!.props.zone as Pt[], MG2_ITEMS.find((i) => i.name === 'NumbersAdvantage')!.props.offence as Pt[],
  MG2_ITEMS.find((i) => i.name === 'NumbersAdvantage')!.props.defence as Pt[]);
ok('demo zone count computed (not typed), offence outnumbers', cz.o > cz.x && cz.x >= 1, `${cz.o} v ${cz.x}`);

// ------------------------------------------------------------------ deterministic frame checks
let edge = 0;
const r = M.rng(11);
for (let i = 0; i < 500; i++) {
  const z = M.zoomTransform([r() * 1080, r() * 1920], 1 + r() * 1.2);
  if (z.tx > 1e-9 || z.ty > 1e-9 || z.tx + 1080 * z.s < 1080 - 1e-6 || z.ty + 1920 * z.s < 1920 - 1e-6 || z.s > M.ZOOM_MAX) edge++;
}
ok('tactical zoom never shows an edge, scale <= 1.6 (500 random cases)', edge === 0, `${edge}`);
const z1 = M.zoomTransform([100, 100], 1);
ok('zoom scale 1 = identity', z1.s === 1 && z1.tx === 0 && z1.ty === 0);
const zf = M.zoomTransform([540, 900], 1.4);
const zs = M.zoomed([540, 900], zf);
ok('zoom pulls the focus toward the safe-area centre', Math.abs(zs[0] - 495) < 60 && Math.abs(zs[1] - 860) < 60, zs.map((v) => v.toFixed(0)).join(','));
ok('zoom amount 0 -> 1 -> 0', M.zoomAmount(0.1, 0.3, 0.5, 1, 0.5) === 0 && M.zoomAmount(1.2, 0.3, 0.5, 1, 0.5) === 1 && M.zoomAmount(2.4, 0.3, 0.5, 1, 0.5) === 0);
const tl = (f: number) => M.compareTimeline(f, 30, 1.0, 0.4, 0.5);
ok('compare: A plays, holds, rewinds to frame 0, then B from 0', tl(10).phase === 'a' && tl(10).a === 10 && tl(35).phase === 'hold' && tl(35).a === 30 &&
  tl(50).phase === 'rewind' && tl(56).phase === 'rewind' && tl(57).phase === 'b' && tl(57).b === 0 && tl(58).b === 1);
let mono = true; for (let f = 45; f < 57; f++) if (tl(f + 1).phase === 'rewind' && tl(f + 1).a > tl(f).a) mono = false;
ok('compare: rewind runs backwards monotonically', mono);
ok('slow-mo source frame = floor(f * rate)', M.slowSource(10, 0.4) === 4 && M.slowSource(0, 0.4) === 0 && M.slowSource(100, 2) === 100);
ok('rack focus endpoints', M.focusYAt(0, 1000, 600, 1, 0.5) === 1000 && M.focusYAt(2, 1000, 600, 1, 0.5) === 600 && M.focusYAt(5, 1000, undefined, 1, 1) === 1000);
ok('screen pulse 0 before / 1 on the beat / decays', M.pulseLevel(0.2, [0.4]) === 0 && near(M.pulseLevel(0.4, [0.4]), 1) && M.pulseLevel(1.0, [0.4]) < 0.05);
const pA = JSON.stringify(M.particleField(1.3, 30, 7, {x: 0, y: 0, w: 1080, h: 1920}, 'dust'));
ok('particles deterministic for a seed', pA === JSON.stringify(M.particleField(1.3, 30, 7, {x: 0, y: 0, w: 1080, h: 1920}, 'dust')));
ok('particles differ across seeds', pA !== JSON.stringify(M.particleField(1.3, 30, 8, {x: 0, y: 0, w: 1080, h: 1920}, 'dust')));
ok('particles stay in their area', M.particleField(7.7, 60, 3, {x: 100, y: 200, w: 300, h: 400}, 'embers').every((p) => p.y >= 200 && p.y <= 600 && p.x >= 80 && p.x <= 420));
ok('burst starts at the origin and spreads', M.burstSparks(0, 10, 3, 260).every((p) => near(p.x, 0) && near(p.y, 0)) && M.burstSparks(0.4, 10, 3, 260).some((p) => Math.abs(p.x) > 50));
ok('score bug: events roll the score', M.scoreAt(62, [{t: 1.1, pts: 3}], 1.0) === 62 && M.scoreAt(62, [{t: 1.1, pts: 3}], 1.2) === 65);
ok('clock format m:ss / ss.s', M.clockText(125) === '2:05' && M.clockText(58.44) === '58.4' && M.clockText(-3) === '0.0');
ok('advantage clamped -2..2 and eased', M.advantageAt(0, 0, 1.5, 0.4, 1) === 0 && near(M.advantageAt(5, 0, 9, 0.4, 1), 2) && near(M.advantageAt(1.4, 0, 1.5, 0.4, 1), 1.5));
const pairs = MG2_ITEMS.find((i) => i.name === 'MatchupLinks')!.props.pairs as M.MatchupPair[];
const loose = pairs.filter((p) => M.matchupGap(p, 0).loose).length;
ok('demo matchups: exactly one loose (X4 helping, red)', loose === 1, `${loose}`);
ok('red only for defensive errors', M.roleColour('O', false) === MG.gold && M.roleColour('X', false) === MG.white && M.roleColour('X', true) === MG.red && M.roleColour('O', false) !== MG.red);
ok('tag flips left near the right safe edge', M.tagSide([900, 800], 200) === 'left' && M.tagSide([300, 800], 200) === 'right');
ok('freeze push capped at 8 %', FREEZE_MAX_PUSH <= 1.08);
const pl = MG2_ITEMS.find((i) => i.name === 'PassLine')!.props;
const lane = M.laneCheck(M.ptAt(pl.from as M.Track, 0.6), M.ptAt(pl.to as M.Track, 1.15), (pl.defenders as M.Track[]).map((d) => M.ptAt(d, 0.6)));
ok('demo pass lane measured', typeof lane.clear === 'boolean', lane.clear ? 'CLEAR' : `BLOCKED by X${lane.blocker + 1}`);

// ------------------------------------------------------------------ gallery timeline (qcfix: 1-frame navy hole at 81.2 s)
ok('gallery items contiguous (no gap / overlap between Sequences)', MG2_STARTS.every((s0, i) => i === 0 ? s0 === 0 : s0 === MG2_STARTS[i - 1] + itemFrames(MG2_ITEMS[i - 1])) &&
  MG2_TOTAL === MG2_STARTS[MG2_STARTS.length - 1] + itemFrames(MG2_ITEMS[MG2_ITEMS.length - 1]));
const tr = MG2_ITEMS.find((i) => specName(i.name) === 'TwoReadsIntro')!;
ok('TwoReadsIntro gallery item: sequential is passed EXPLICITLY, content solid from frame 0', tr.props.mode === 'sequential' && tr.props.contentFade === false);

// ------------------------------------------------------------------ static source checks (legibility at 360x640, palette)
const dir = path.resolve('src/lab/mg2');
if (fs.existsSync(dir)) {
  const files = fs.readdirSync(dir).filter((f) => f.endsWith('.tsx'));
  const small: string[] = [], hexes = new Set<string>();
  const allowed = new Set(['#0B1C3D', '#060F22', '#C9A24D', '#A9842F', '#E6C374', '#FFFFFF', '#FAFAF7', '#E4572E', '#E06A2C', '#000', '#FFF4DC']);
  for (const f of files) {
    const s = fs.readFileSync(path.join(dir, f), 'utf8');
    for (const m of s.matchAll(/fontSize[=:]\s*\{?\s*(\d+)/g)) if (+m[1] < 22) small.push(`${f}:${m[1]}`);
    for (const m of s.matchAll(/#[0-9A-Fa-f]{3,6}\b/g)) hexes.add(m[0].toUpperCase());
  }
  ok('no font below 22 px (>= 7 px at 360x640)', small.length === 0, small.join(','));
  const off = [...hexes].filter((h) => !allowed.has(h));
  ok('only brand palette hex colours (+ ball orange, black, warm light)', off.length === 0, off.join(','));
  const intros = fs.readFileSync(path.resolve('src/lab/mg/intros.tsx'), 'utf8');
  ok('TwoReadsIntro default mode stays split (session-1 default; sequential is opt-in)', /mode = 'split'/.test(intros) && !/mode = 'sequential'/.test(intros));
} else console.log('SKIP static source checks (run from template/)');

console.log(fails ? `${fails}/${n} FAILED` : `ALL PASS (${n})`);
process.exit(fails ? 1 : 0);
