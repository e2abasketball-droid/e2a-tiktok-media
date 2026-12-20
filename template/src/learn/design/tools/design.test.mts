// E2A Learn DESIGN LAB unit tests (pure functions only, no render).
//   cd template && npx tsx --test src/learn/design/tools/design.test.mts
// Uses the real props of one Learn master when /tmp/learnreg/props_cur/004.json exists (data cache, not in git); the
// synthetic checks always run.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {fitCaption} from '../PhoneCaption.tsx';
import {stateOf} from '../PlaybackBug.tsx';
import {contrast, phonePx} from '../tokens.ts';
import {freezeWindows, spotTarget} from '../pure.ts';
import {classifyCuts} from '../CutWipe.tsx';
import {adaptTo916, applyKits, splitShots} from '../transforms.ts';
import type {AdaptReport} from '../transforms.ts';
import {gapAt} from '../LiveGap.tsx';
import {chapterSpans} from '../ChapterRail.tsx';

const REAL = '/tmp/learnreg/props_cur/004.json';
const real = fs.existsSync(REAL) ? JSON.parse(fs.readFileSync(REAL, 'utf8')) : null;

test('phone px + brand contrast', () => {
  assert.equal(phonePx(46, 1920, 390).toFixed(1), '9.3');
  assert.ok(contrast('#FFFFFF', '#0B1C3D') > 16);
  assert.ok(contrast('#C9A24D', '#0B1C3D') >= 7);
});

test('caption auto-fit never exceeds the size range and flags 2 lines', () => {
  const a = fitCaption('GET THROUGH THE SCREEN', 68, 54, 1580);
  assert.equal(a.size, 68); assert.equal(a.lines, 1);
  const b = fitCaption('X'.repeat(80), 68, 54, 1580);
  assert.equal(b.size, 54); assert.equal(b.lines, 2);
});

test('playback states', () => {
  assert.equal(stateOf(1), 'real'); assert.equal(stateOf(0.033), 'freeze'); assert.equal(stateOf(0.4), 'slow');
  assert.equal(stateOf(-1), 'rewind'); assert.equal(stateOf(2), 'fast');
});

test('freeze windows from a synthetic remap (exact + crawl)', () => {
  const laid = {shot: {remap: [[0, 1], [2, 1], [4, 3], [6, 3.05], [8, 5]]}, start: 0, end: 8, index: 0};
  const w = freezeWindows({laid, play: {marks: {}} as never, toLocal: (a: number) => a});
  assert.deepEqual(w, [[0, 2], [4, 6]]);
});

test('chapter spans are contiguous', () => {
  const items = [{type: 'chapter', n: 1, total: 2, title: 'A', from: 10, to: 14}, {type: 'chapter', n: 2, total: 2, title: 'B', from: 50, to: 54}, {type: 'outro', line1: '', line2: '', from: 90, to: 95}];
  const s = chapterSpans(items as never);
  assert.deepEqual(s.map((x) => [x.from, x.to]), [[10, 50], [50, 90]]);
});

test('spotlight only for one unambiguous ring', () => {
  const shot = {ov3: [{type: 'ring', player: 'X5', from: 0, to: 3}]};
  assert.equal(spotTarget(shot, 1, (a: number) => a, 5, {})?.player, 'X5');
  const two = {ov3: [{type: 'ring', player: 'X5', from: 0, to: 3}, {type: 'ring', player: 'X4', from: 0, to: 3}]};
  assert.equal(spotTarget(two, 1, (a: number) => a, 5, {}), null);
});

test('real master: transforms are pure and adaptTo916 frames every visible player', {skip: !real}, () => {
  const ep = real.episode;
  const before = JSON.stringify(ep.shots[2].camera);
  const rep: AdaptReport[] = [];
  const v = adaptTo916(ep, {}, rep);
  assert.equal(JSON.stringify(ep.shots[2].camera), before, 'input not mutated');
  assert.ok(rep.length > 50);
  const ok = rep.filter((r) => r.fitted && r.inFrame >= 1).length;
  assert.ok(ok / rep.length > 0.95, `fitted ${ok}/${rep.length}`);
  assert.notEqual(v.shots[2].camera[0].rig.dist, ep.shots[2].camera[0].rig.dist);
  const k = applyKits(ep, 'contrast');
  assert.equal(k.plays['drop-good'].kitById.X5.jersey, '#3E6FB8');
  assert.equal(ep.plays['drop-good'].kitById, undefined);
  const s = splitShots(ep, [{shot: '03-late', play: 'hedge-good'}]);
  assert.equal(s.shots.find((x: {id: string}) => x.id === '03-late').split.dir, 'h');
});

test('real master: live gap = floor distance from the play tracks', {skip: !real}, () => {
  const p = real.episode.plays['hedge-late'];
  const d = gapAt(p, 'X5', 'O5', 4.0)!;
  assert.ok(d > 5 && d < 6.5, String(d));
  assert.ok(gapAt(real.episode.plays['hedge-good'], 'X5', 'O5', 5.5)! < 1.5);
});

test('real master: cut classifier runs on every boundary', {skip: !real}, () => {
  const c = classifyCuts(real.episode, real.learn);
  assert.equal(c.length, real.episode.shots.length - 1);
});
