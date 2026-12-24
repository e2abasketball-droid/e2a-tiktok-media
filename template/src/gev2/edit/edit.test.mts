// node --experimental-strip-types --test src/gev2/edit/edit.test.mts      (from template/)
import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';
import {bezier, DUR, EASE, FORMATS, go, PLATFORMS, read, riseOf, TYPE} from './design.ts';
import {lintEdit} from './lint.ts';
import {clockText, distanceOf, peakOf, speedOf, spellsOf} from './metrics.ts';
import {layout, progress, ramp, shotAt, signatures, transAt} from './timeline.ts';

const S = (...d: number[]) => d.map((duration) => ({duration}));
const near = (a: number, b: number, e = 1e-6) => assert.ok(Math.abs(a - b) <= e, `${a} is not ${b} +- ${e}`);

test('timeline: shots overlap only while the transition lasts', () => {
  const t = layout(S(2, 3, 1), [{after: 0, type: 'whip', frames: 10}, {after: 1, type: 'cut'}], 30);
  assert.deepEqual(t.slots.map((s) => [s.from, s.n]), [[0, 60], [50, 90], [140, 30]]);
  assert.equal(t.total, 170);
  assert.equal(t.trans.length, 1);
  assert.equal(transAt(t, 49), undefined);
  assert.equal(transAt(t, 50)?.type, 'whip');
  assert.equal(transAt(t, 59)?.type, 'whip');
  assert.equal(transAt(t, 60), undefined);
});
test('timeline: a change touches only the frames it can change (exporter)', () => {
  const e = () => ({fps: 30, format: 'reel', shots: [{duration: 2, style: 'a'}, {duration: 3, style: 'a'}, {duration: 1, style: 'a'}], cuts: [{after: 0, type: 'whip', frames: 10}], layers: [{type: 'chapter', t0: 3, t1: 4}, {type: 'closing', t0: 5}]}) as any;
  const base = signatures(e()), diff = (f: (x: any) => void) => { const x = e(); f(x); const q = signatures(x); return base.map((v, i) => (q[i] === v ? -1 : i)).filter((i) => i >= 0); }, ends = (a: number[]) => [a[0], a[a.length - 1]];
  assert.equal(base.length, 170);
  assert.deepEqual(diff(() => {}), []);
  assert.deepEqual(ends(diff((x) => { x.shots[1].style = 'b'; })), [50, 139]);                    // the shot with its part of the whip
  assert.deepEqual(ends(diff((x) => { x.cuts[0].args = {dir: 1}; })), [0, 139]);                                     // both shots of a cut
  assert.deepEqual(ends(diff((x) => { x.layers[0].title = 'x'; })), [72, 138]);                                  // 0.6 s before and after
  assert.equal(diff((x) => { x.format = 'square'; }).length, 170);
});
test('timeline: another word in a subtitle or an earlier end is not the whole film again (exporter)', () => {
  const e = () => ({fps: 30, format: 'reel', shots: [{duration: 4}, {duration: 2}], layers: [{type: 'subtitles', t0: 0, t1: 6, args: {y: 0.7, cues: [{t0: 0.5, t1: 1.5, text: 'a'}, {t0: 3, t1: 3.5, text: 'b'}]}}]}) as any;
  const base = signatures(e()), diff = (f: (x: any) => void) => { const x = e(); f(x); const q = signatures(x); return base.map((v, i) => (q[i] === v ? -1 : i)).filter((i) => i >= 0); }, ends = (a: number[]) => [a[0], a[a.length - 1], a.length];
  assert.deepEqual(diff(() => {}), []);
  assert.deepEqual(ends(diff((x) => { x.layers[0].args.cues[1].text = 'c'; })), [72, 123, 52]);                     // the cue, 0.6 s before and after
  assert.deepEqual(ends(diff((x) => { x.shots[1].duration = 1; x.layers[0].t1 = 5; })), [120, 179, 60]);             // the last shot
  assert.deepEqual(ends(diff((x) => { x.layers[0].t1 = 5.9; })), [159, 179, 21]);                                    // the subtitles end earlier: where they fade
  assert.equal(diff((x) => { x.layers[0].args.y = 0.6; }).length, 180);                                              // another place: every frame
});
test('timeline: progress is new in every frame, symmetric, never 0 or 1', () => {
  const t = layout(S(2, 2), [{after: 0, type: 'whip', frames: 10}], 30).trans[0], p = Array.from({length: 10}, (_, i) => progress(t, t.from + i));
  p.forEach((x, i) => { assert.ok(x > 0 && x < 1); if (i) assert.ok(x > p[i - 1]); near(x + p[9 - i], 1); });
});
test('timeline: impossible edits are refused', () => {
  assert.throws(() => layout(S(2, 2), [{after: 1, type: 'whip'}]), /cut after shot 1/);
  assert.throws(() => layout(S(2, 2), [{after: 0, type: 'whip', frames: 30}]), /allowed 8-14/);
  assert.throws(() => layout(S(2, 0.5, 2), [{after: 0, type: 'whip', frames: 10}, {after: 1, type: 'whip', frames: 10}]), /shorter than its two transitions/);
  assert.throws(() => layout(S(2, 2, 2), [{after: 0, type: 'whip'}, {after: 0, type: 'cut'}]), /two cuts/);
});
test('timeline: a layer belongs to the shot that is seen', () => {
  const t = layout(S(2, 2), [{after: 0, type: 'whip', frames: 10}], 30);
  assert.equal(shotAt(t, 10), 0);
  assert.equal(shotAt(t, 51), 0);
  assert.equal(shotAt(t, 58), 1);
  assert.equal(shotAt(t, 100), 1);
});
test('speed ramp: faster at the cut, never backwards, the rest of the shot is untouched', () => {
  const v = (k: [number, number][], i: number) => (k[i][1] - k[i - 1][1]) / (k[i][0] - k[i - 1][0]);
  const a = ramp([[0, 1], [2, 3]], 2, 'end', 0.4, 2.6), b = ramp([[0, 4], [2, 6]], 2, 'start', 0.4, 2.6);
  for (const k of [a, b]) for (let i = 1; i < k.length; i++) assert.ok(v(k, i) > 0.99, JSON.stringify(k));
  near(a[0][1], 1); near(v(a, 1), 1, 1e-6); assert.ok(v(a, a.length - 1) > 2); near(a[a.length - 1][0], 2);
  near(b[b.length - 1][1], 6); near(b[0][0], 0); assert.ok(v(b, 1) > 2); near(v(b, b.length - 1), 1, 1e-6);
  const c = ramp([[0, 0], [2, 2]], 2, 'start', 0.4, 2.6); // no play before second 0: still never negative, never backwards
  assert.ok(c[0][1] >= 0); for (let i = 1; i < c.length; i++) assert.ok(c[i][1] > c[i - 1][1]);
});
test('curves: start at 0, end at 1, monotone; text is read before it leaves', () => {
  for (const f of [...Object.values(EASE), bezier(0.3, 0, 0.2, 1)]) { near(f(0), 0); near(f(1), 1); let q = 0; for (let x = 0; x <= 1; x += 0.01) { const y = f(x); assert.ok(y >= q - 1e-6); q = y; } }
  assert.equal(go(1, 1.2, 0.4), 0); assert.equal(go(2, 1.2, 0.4), 1);
  assert.ok(read('LATE') >= DUR.min && read('The big is never alone') > read('LATE'));
});
test('World Type letters: under the floor before, standing, under the floor after', () => {
  const a = {from: 0.5, to: 3}, n = 5;
  for (let i = 0; i < n; i++) { assert.equal(riseOf(0.4, i, n, a), 0); assert.ok(riseOf(1.9, i, n, a) > 0.995); assert.ok(riseOf(3.05, i, n, a) < 0.01, `${riseOf(3.05, i, n, a)}`); }
  assert.ok(riseOf(0.7, 0, n, a) > riseOf(0.7, 4, n, a));
  // one letter per beat: exact, however long the word is, and all of them go out in the same frame
  const b = {from: 0.5, to: 4, in: 0.02, out: 0.01, every: 0.476};
  for (let i = 0; i < 3; i++) { assert.equal(riseOf(0.5 + i * 0.476 - 0.001, i, 3, b), 0); assert.equal(riseOf(0.5 + i * 0.476 + 0.03, i, 3, b), 1); assert.equal(riseOf(3.98, i, 3, b), 1); assert.ok(riseOf(4.001, i, 3, b) < 1e-6); }
});
test('sizes: nothing below 34 px, the reel frame keeps the margins of all three apps free', () => {
  for (const [k, v] of Object.entries(TYPE)) if (k !== 'track') assert.ok(v >= 34, k);
  const f = FORMATS.reel;
  for (const p of Object.values(PLATFORMS)) { assert.ok(f.safe.top * f.h >= p.top); assert.ok(f.safe.bottom * f.h >= p.bottom); assert.ok(f.safe.rightLow * f.w >= p.right); }
});
// ---------------------------------------------------------------- figures from motion
const walk = (v: number, T = 4, fps = 60) => { const n = T * fps + 1, h = new Float32Array(n * 3); for (let i = 0; i < n; i++) { h[i * 3] = (v * i) / fps; h[i * 3 + 1] = 0.03 * Math.sin(i * 0.4); h[i * 3 + 2] = 1; } return {fps, n, duration: T, players: {O1: {hips: h}}, ball: {holder: [[0, 'O1'], [60, null], [90, 'O5'], [150, null], [170, 'O5']] as [number, string | null][]}}; };
test('speed and distance are those of the body, not of its sway', () => {
  const a = walk(5);
  near(speedOf(a, 'O1', 2), 18, 0.15);
  near(distanceOf(a, 'O1', 1, 3), 10, 0.1);
  assert.equal(distanceOf(a, 'O1', 2, 2), 0);
  near(peakOf(a, 'O1', 0.5, 3).v, 18, 0.2);
  near(speedOf(walk(0), 'O1', 2), 0, 0.6);
});
test('possession: one spell per player, only the past', () => {
  const a = walk(1);
  assert.deepEqual(spellsOf(a, 0.5), [{id: 'O1', t0: 0, t1: 0.5}]);
  assert.deepEqual(spellsOf(a, 3).map((s) => s.id), ['O1', 'O5']);
  near(spellsOf(a, 3)[1].t0, 1.5); near(spellsOf(a, 3)[1].t1, 3);
  assert.equal(clockText(72.4), '1:12'); assert.equal(clockText(9.96), '10.0'); assert.equal(clockText(-1), '0.0');
});
test('the real baked plays give human speeds', {skip: !fs.existsSync('/tmp/gev2/anim/gev2-spain.anim.json')}, () => {
  const d = JSON.parse(fs.readFileSync('/tmp/gev2/anim/gev2-spain.anim.json', 'utf8')), f32 = (s: string) => { const b = Buffer.from(s, 'base64'); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
  const a = {fps: d.fps, n: d.n, duration: d.duration, players: Object.fromEntries(Object.entries(d.players as Record<string, any>).map(([k, p]) => [k, {hips: f32(p.hips)}])), ball: d.ball};
  for (const id of Object.keys(a.players)) { const p = peakOf(a, id, 0, a.duration); assert.ok(p.v > 0 && p.v < 34, `${id} ${p.v}`); }
});
// ---------------------------------------------------------------- lint
const ed = (layers: any[], cuts: any[] = []) => ({shots: S(3, 3), cuts, layers});
test('lint: a calm edit passes', () => {
  assert.deepEqual(lintEdit(ed([{type: 'hook', t0: 0, t1: 2.4, args: {lines: ['Spain', 'pick & roll']}}, {type: 'subtitles', args: {cues: [{t0: 0, t1: 2, text: 'The help is late.'}]}}, {type: 'pulse', t0: 2.6, t1: 3.1}, {type: 'word', t0: 2.6, t1: 4, args: {text: 'Late'}}])), []);
});
test('lint: finds three graphics, two titles in one place, short reading time, long subtitles, red without a reason', () => {
  const rules = (l: any[]) => lintEdit(ed(l)).map((f) => f.rule);
  assert.ok(rules([{type: 'callout', args: {text: 'A'}}, {type: 'speed', args: {id: 'O1'}}, {type: 'word', args: {text: 'B'}}]).includes('two at a time'));
  assert.ok(rules([{type: 'hook', args: {lines: ['A']}}, {type: 'number', args: {value: 2, label: 'm'}}]).includes('zone'));
  assert.ok(rules([{type: 'word', t0: 1, t1: 1.5, args: {text: 'Too short'}}]).includes('reading'));
  assert.ok(rules([{type: 'subtitles', args: {cues: [{t0: 0, t1: 2, text: 'a\nb\nc'}]}}]).includes('subtitle'));
  assert.ok(rules([{type: 'callout', args: {text: 'Late', error: true}}]).includes('red'));
  assert.ok(rules([{type: 'player', args: {id: 'O1'}}, {type: 'subtitles', args: {cues: [{t0: 0, t1: 2, text: 'x'}]}}]).includes('zone'));
  assert.ok(rules([{type: 'word', t0: 9, t1: 12, args: {text: 'x'}}]).includes('time'));
});
test('lint: three transitions in ten seconds are too many, two are fine', () => {
  const n = (k: number) => lintEdit({shots: S(3, 3, 3, 3), cuts: Array.from({length: k}, (_, i) => ({after: i, type: 'whip', frames: 10})), layers: []}).filter((f) => f.rule === 'cut').length;
  assert.equal(n(3), 1); assert.equal(n(2), 0);
});
test('lint: World Type is one short word per shot and the headline', () => {
  const w = (args: any) => ({fx: 'worldType', args}), rules = (fx: any[], layers: any[] = [], format = 'reel') => lintEdit({format, shots: [{duration: 3, fx}], layers}).map((f) => f.rule);
  assert.deepEqual(rules([w({lines: ['Spain'], from: 0.1})]), []);
  assert.deepEqual(rules([w({lines: ['Transition']})]), ['world']);
  assert.deepEqual(rules([w({lines: ['Transition']})], [], 'learn'), []);
  assert.deepEqual(rules([w({lines: ['One']}), w({lines: ['Two']})]), ['world']);
  assert.deepEqual(rules([w({lines: ['Spain']})], [{type: 'hook', t0: 0, t1: 2.5, args: {lines: ['Spain']}}]), ['world']);
  assert.deepEqual(rules([w({lines: ['Spain'], to: 1})], [{type: 'hook', t0: 1.2, t1: 3, args: {lines: ['Spain']}}]), []);
});
test('lint: a replay carries its mark and is slow; the way it runs forward is no replay', () => {
  const play = {id: 'p', tracks: {O1: [[0, 0, 0], [9, 1, 1]]}, ball: []}, shot = (...time: [number, number][]) => ({duration: time[time.length - 1][0], play, time});
  const rules = (shots: any[], layers: any[] = []) => lintEdit({shots, layers}).map((f) => `${f.level} ${f.rule}`), one = shot([0, 1], [3, 4]), slow = shot([0, 2.5], [2, 3.3]), fast = shot([0, 2], [1.5, 3.5]);
  assert.deepEqual(rules([one, shot([0, 3.95], [2, 6])]), []);
  assert.deepEqual(rules([one, slow]), ['FAIL replay']);
  assert.deepEqual(rules([one, slow], [{type: 'replay', t0: 3.02, t1: 4.9}]), []);
  assert.deepEqual(rules([one, fast], [{type: 'replay', t0: 3.02, t1: 4.4}]), ['WARN replay']);
  assert.deepEqual(rules([one, slow], [{type: 'replay', t0: 0, t1: 1}]), ['FAIL replay']);
  // a list of cameras on the same moment names its reason: it stays on the list, as a warning
  assert.deepEqual(rules([one, {...slow, again: 'camera sheet'}]), ['WARN replay']);
  // a frozen picture and another play are no replay
  assert.deepEqual(rules([one, shot([0, 4], [2, 4.01])]), []);
  assert.deepEqual(rules([one, {...slow, play: {...play, id: 'q'}}]), []);
});
test('lint: no sweep over the moment the ball leaves the hand', () => {
  const play = {id: 'p', tracks: {}, ball: [{type: 'hold', player: 'O1', from: 0, to: 3.1}, {type: 'pass', from: 'O1', to: 'O5', t0: 3.1, t1: 4}]}, S2 = [{duration: 3, play, time: [[0, 0], [3, 3]]}, {duration: 3, play, time: [[0, 3], [3, 6]]}] as any[];
  const rules = (cuts: any[]) => lintEdit({shots: S2, cuts, layers: []}).map((f) => `${f.level} ${f.rule}`);
  assert.deepEqual(rules([{after: 0, type: 'goldSweep', frames: 12}]), ['FAIL release']);
  assert.deepEqual(rules([]), []);
  const late = [S2[0], {duration: 3, play: {...play, ball: [{type: 'pass', from: 'O1', to: 'O5', t0: 4, t1: 5}]}, time: [[0, 3], [3, 6]]}];
  assert.deepEqual(lintEdit({shots: late as any[], cuts: [{after: 0, type: 'goldSweep', frames: 12}], layers: []}), []);
});
