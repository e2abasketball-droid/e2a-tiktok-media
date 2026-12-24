// vis3int tests (plain asserts): label layout port, combined overlay budget, HELP LATE helper choice, gallery race fix (static).
//   cd template && node --experimental-strip-types src/lab/vis3/vis3int.test.mts
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import {SAFE_9x16, makeProjector} from '../project3d.ts';
import type {V2} from '../project3d.ts';
import type {LabelItem} from '../vi/labelLayout.ts';
import {bodyRect, labelRect, totalOverlap} from '../vi/labelLayout.ts';
import {labelBodyOverlap, labelLayer, layoutVis3Labels, vis3LabelPrio} from './labels.ts';
import {MAX_OVERLAYS, viLiveCount, vis3Allowed} from './budget.ts';
import {driveHelper, drivesOf, vis3Timeline} from './layers.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const SRC = path.join(here, '..', '..');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(SRC, '..', 'tactical', 'plays', `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };

// a Mobile-First-like elevated camera on the half court
const play = load('switch-b-drive');
const cam = camera3At(play, [{at: 0, rig: {type: 'orbit', target: [0, 4.5, 0.6], dist: 15, pitch: 55, yaw: 0, fov: 42}}] as never, 0, 0);
const pr = makeProjector(cam, 1080, 1920);
const R: V2 = [1, 0], U: V2 = [0, 1];
const item = (key: string, c: V2, prio = 0): LabelItem => ({key, c, right: R, up: U, hw: 1.1, hh: 0.35, z: 0.02, prio});

test('labelLayer / prio: key prefix -> layer; first requested layer wins; errors always first', () => {
  assert.equal(labelLayer('sup:l'), 'superiority');
  assert.equal(labelLayer('win:O2@0:l'), 'window');
  assert.equal(labelLayer('err:X4:t'), 'error');
  const L = ['space', 'superiority', 'mismatch'];
  assert.ok(vis3LabelPrio('sup:l', L) > vis3LabelPrio('mm:X1:l', L));
  assert.ok(vis3LabelPrio('err:X4:t', L) > vis3LabelPrio('sup:l', L));
});

test('deoverlap: two stacked vis3 labels end with 0 px overlap, order-independent', () => {
  const its = [item('sup:l', [0.2, 5]), item('mm:X1:l', [0.4, 5.1])];
  assert.ok(totalOverlap(pr, its, {}) > 1000, 'fixture must overlap');
  const pos = layoutVis3Labels(pr, its, SAFE_9x16);
  assert.equal(totalOverlap(pr, its, pos), 0);
  const pos2 = layoutVis3Labels(pr, its.slice().reverse(), SAFE_9x16);
  for (const k of Object.keys(pos)) assert.deepEqual(pos[k], pos2[k]);
});

test('avoidPlayers: a label sitting on a standing player slides to his feet (overlap -85 %, top within 10 px of the body box)', () => {
  const body: V2 = [0, 5.4];
  const its = [item('sup:l', [0, 5.6])];
  assert.ok(labelBodyOverlap(pr, its, {}, [body]) > 0, 'fixture must overlap the body');
  const off = layoutVis3Labels(pr, its, SAFE_9x16);
  assert.ok(labelBodyOverlap(pr, its, off, [body]) > 0, 'without avoidPlayers the label stays on the body');
  const on = layoutVis3Labels(pr, its, SAFE_9x16, {bodies: [body]});
  const before = labelBodyOverlap(pr, its, off, [body]), after = labelBodyOverlap(pr, its, on, [body]);
  assert.ok(after < before * 0.15, `overlap ${before.toFixed(0)} -> ${after.toFixed(0)} px²`);
  const r = labelRect(pr, on['sup:l'], R, U, 1.1, 0.35, 0.02)!, b = bodyRect(pr, body)!;
  assert.ok(r.y0 >= b.y1 - 10, `label top ${r.y0.toFixed(0)} vs feet ${b.y1.toFixed(0)}`);
  assert.ok(r.y1 <= SAFE_9x16.bottom + 0.5, 'stays inside the safe area');
});

test('avoidPlayers is continuous: 2 cm of player motion moves the label by < 15 px (slides, never jumps)', () => {
  const its = [item('sup:l', [0, 5.6])];
  let prev: V2 | null = null, maxStep = 0;
  for (let k = 0; k <= 60; k++) {
    const body: V2 = [-0.6 + k * 0.02, 5.4];
    const c = layoutVis3Labels(pr, its, SAFE_9x16, {bodies: [body]})['sup:l'];
    const s = pr.project([c[0], c[1], 0.02]);
    if (prev) { const p = pr.project([prev[0], prev[1], 0.02]); maxStep = Math.max(maxStep, Math.hypot(s.x - p.x, s.y - p.y)); }
    prev = c;
  }
  assert.ok(maxStep < 15, `max step ${maxStep.toFixed(1)} px`);
});

test('combined budget: vis3 gets what shot.vi leaves, total <= 2, never negative, listed order', () => {
  assert.equal(MAX_OVERLAYS, 2);
  assert.deepEqual(vis3Allowed(['space', 'superiority', 'mismatch'], undefined, 0), ['space', 'superiority']);
  assert.deepEqual(vis3Allowed(['space', 'superiority'], 1, 0), ['space']);
  assert.deepEqual(vis3Allowed(['space', 'superiority'], undefined, 1), ['space']);
  assert.deepEqual(vis3Allowed(['space', 'superiority'], 2, 2), []);
  assert.deepEqual(vis3Allowed(['space'], undefined, 3), []);
});

test('viLiveCount: none = 0, no VI budget = every listed layer, VI budget = its live picks (<= budget)', () => {
  const p = load('lab-lm-right-v2');
  assert.equal(viLiveCount(p, undefined, 2), 0);
  assert.equal(viLiveCount(p, {layers: ['roles', 'closeout', 'rotations']}, 2), 3);
  for (let t = 0; t <= p.duration; t += 0.5) {
    const c = viLiveCount(p, {layers: ['rotations', 'closeout', 'roles'], budget: 2}, t);
    assert.ok(c >= 0 && c <= 2, `t ${t} count ${c}`);
    assert.ok(vis3Allowed(['space', 'superiority'], undefined, c).length + c <= 2);
  }
});

test('HELP LATE switch-b-drive: helper is X4 (play: "X4 rotates late", role "low man, late help"), not X1 who fronts the post', () => {
  const dv = drivesOf(play);
  assert.equal(dv.length, 1);
  assert.equal(driveHelper(play, dv[0]), 'X4');
  const tl = vis3Timeline(play, 15);
  const flagged = Object.keys(tl.tracks).filter((k) => k.startsWith('err:') && tl.tracks[k].some((v) => v === 'help-late'));
  assert.deepEqual(flagged, ['err:X4']);
});

test('HELP LATE unchanged where it already matched the play: chicago-v3-trail-drive X4, chicago-v2-a-trail X4', () => {
  for (const id of ['chicago-v3-trail-drive', 'chicago-v2-a-trail']) {
    const p = load(id);
    assert.equal(driveHelper(p, drivesOf(p)[0]), 'X4', id);
  }
});

test('gallery race fix: Lab comp uses the committed assets hook, which releases the frame in an effect after the logo commit', () => {
  const lab = fs.readFileSync(path.join(here, 'VIS3Lab.tsx'), 'utf8');
  assert.match(lab, /import \{useAssetsCommitted as useAssets\} from '\.\.\/stable\/useAssetsCommitted'/);
  const hook = fs.readFileSync(path.join(SRC, 'lab', 'stable', 'useAssetsCommitted.ts'), 'utf8');
  assert.match(hook, /React\.useEffect\(\(\) => \{ if \(logo\) continueRender\(h\); \}, \[logo, h\]\);/);
  assert.doesNotMatch(hook.split('export const useAssetsCommitted')[1], /setLogo\(img\);\s*continueRender/);
});

test('Tactical3D: shot.vis3 is opt-in (null child without it) and goes through the combined budget', () => {
  const t3 = fs.readFileSync(path.join(SRC, 't3d', 'Tactical3D.tsx'), 'utf8');
  assert.match(t3, /const vis3Layers = shot\.vis3 \? vis3Allowed\(shot\.vis3\.layers, shot\.vis3\.budget, viLiveCount\(play, shot\.vi, pt\)\) : \[\];/);
  // vis3polish: the single-instance branch is now `vis3One(...)` (same JSX), after the opt-in xfade branch
  assert.match(t3, /shot\.vis3 && vis3Layers\.length \? vis3One\(shot\.vis3, vis3Layers, `vis3:\$\{shot\.id\}`, c, w, h\) : null;/);
});

console.log(`\n${n} vis3int tests passed`);
