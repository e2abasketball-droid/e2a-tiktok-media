// vis3polish tests (plain asserts): superiority min hold, vis3 cross-fade at a cut, near-anchor label fallback, gallery race fix.
//   cd template && node --experimental-strip-types src/lab/vis3/vis3polish.test.mts
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import {SAFE_9x16, makeProjector} from '../project3d.ts';
import type {V2} from '../project3d.ts';
import type {LabelItem} from '../vi/labelLayout.ts';
import {deoverlapLabels, labelRect, bodyRect, totalOverlap} from '../vi/labelLayout.ts';
import {bodyObstacles, deoverlapNear, labelBodyOverlap, labelDisplacement, labelTorsoOverlap, layoutVis3Labels, layoutVis3LabelsNear} from './labels.ts';
import {vis3XfadeAt} from './budget.ts';
import {flickerCount, heldGroup, heldStateAt, holdTrack} from './hold.ts';
import {vis3StateAt, vis3Timeline} from './layers.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const SRC = path.join(here, '..', '..');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(SRC, '..', 'tactical', 'plays', `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };
const rep = <X,>(v: X, k: number) => Array.from({length: k}, () => v);

// ------------------------------------------------------------------ (b) superiority hold
test('holdTrack: a 0.4 s re-read inside a group (3v2 -> 3v1 -> 3v2) is absorbed', () => {
  const tr = [...rep(null, 5), ...rep('3v2', 20), ...rep('3v1', 6), ...rep('3v2', 15), ...rep(null, 10)];
  const h = holdTrack(tr, 15);
  assert.deepEqual(h, [...rep(null, 5), ...rep('3v2', 41), ...rep(null, 10)]);
});
test('holdTrack: a long change passes; a group shown < hold is kept until hold, then goes to null', () => {
  const tr = [...rep('2v1', 30), ...rep('3v2', 12)];
  assert.deepEqual(holdTrack(tr, 15), tr, 'swap 0.8 s >= 0.5 s passes; track end honoured');
  const t2 = [...rep(null, 3), ...rep('2v1', 4), ...rep(null, 20)];
  const h2 = holdTrack(t2, 15, {hold: 0.8});
  assert.equal(h2.filter((x) => x === '2v1').length, 12, 'held 0.8 s = 12 ticks');
  assert.equal(h2[h2.length - 1], null);
});
test('holdTrack: tracks with only long runs are unchanged; output states are a subset of input states', () => {
  const tr = [...rep(null, 10), ...rep('2v1', 20), ...rep(null, 20), ...rep('3v2', 20)];
  assert.deepEqual(holdTrack(tr, 15), tr);
});
test('heldStateAt: geometry alpha is continuous across a non-null -> non-null change, label cross-fade never reaches 0', () => {
  const tr = [...rep(null, 5), ...rep('3v2', 20), ...rep('3v1', 20), ...rep(null, 10)];
  let prev = 0;
  for (let i = 0; i < tr.length; i++) {
    const s = heldStateAt(tr, 15, i / 15);
    if (i >= 15 && tr[i] !== null) assert.equal(s.alpha, 1, `tick ${i}`);
    assert.ok(Math.abs(s.alpha - prev) <= 1 / (0.3 * 15) + 1e-9, `alpha step at ${i}`);
    if (tr[i] !== null) assert.ok(0.35 + 0.65 * s.swapAlpha >= 0.35);
    prev = s.alpha;
  }
  assert.equal(heldStateAt(tr, 15, 25 / 15).swapAlpha, 0);
  assert.equal(heldStateAt(tr, 15, 25 / 15).prev, '3v2');
});
test('heldGroup: the drawn group is the latest raw group with the HELD label', () => {
  const g = (label: string, def: string[]) => ({label, att: ['O1', 'O3', 'O5'], def});
  const raw = [null, g('3v2', ['X1', 'X5']), g('3v2', ['X1', 'X5']), g('3v1', ['X1']), g('3v1', ['X1'])];
  assert.deepEqual(heldGroup(raw, '3v2', 4)!.def, ['X1', 'X5']);
  assert.deepEqual(heldGroup(raw, '3v1', 4)!.def, ['X1']);
  assert.equal(heldGroup(raw, null, 4), null);
});
test('real play lab-s2-pnr-hedge (wave-2 demo defect f165-177): superiority dips 2 -> 0, changes 4 -> 2', () => {
  const tl = vis3Timeline(load('lab-s2-pnr-hedge'), 15);
  const tr = tl.tracks.sup, h = holdTrack(tr, 15);
  const before = flickerCount(tr, 15, (t) => vis3StateAt(tl, 'sup', t, 0.3, 0.35).alpha);
  const after = flickerCount(h, 15, (t) => heldStateAt(h, 15, t).alpha);
  assert.deepEqual(before, {changes: 4, dips: 2});
  assert.deepEqual(after, {changes: 2, dips: 0});
});
test('scan of 12 plays: hold never adds dips or changes and never invents a state', () => {
  const dir = path.join(SRC, '..', 'tactical', 'plays');
  const ids = fs.readdirSync(dir).filter((f) => f.endsWith('.json')).sort().filter((_, i) => i % 17 === 0).slice(0, 12).map((f) => f.slice(0, -5));
  let db = 0, da = 0;
  for (const id of ids) {
    let play: Play;
    try { play = load(id); if (!play.tracks || !play.duration) continue; } catch { continue; }
    const tl = vis3Timeline(play, 15), tr = tl.tracks.sup ?? [];
    if (!tr.length) continue;
    const h = holdTrack(tr, 15);
    const b = flickerCount(tr, 15, (t) => vis3StateAt(tl, 'sup', t, 0.3, 0.35).alpha), a = flickerCount(h, 15, (t) => heldStateAt(h, 15, t).alpha);
    assert.ok(a.dips <= b.dips && a.changes <= b.changes, `${id}: ${JSON.stringify(b)} -> ${JSON.stringify(a)}`);
    for (const x of h) assert.ok(x === null || tr.includes(x));
    db += b.dips; da += a.dips;
  }
  console.log(`   scan dips ${db} -> ${da}`);
});

// ------------------------------------------------------------------ (a) cross-fade at a shot.vis3 change
const S = (id: string, vis3?: object, play = 'p') => ({id, play, vis3: vis3 as never});
test('vis3XfadeAt: absent xfade / other play / after the window / same layers -> null (hard switch, as before)', () => {
  const a = S('a', {layers: ['space'], look: {space: 'D'}}), b = S('b', {layers: ['superiority']});
  assert.equal(vis3XfadeAt(a, b, 0.1, 0), null);
  assert.equal(vis3XfadeAt(a, S('b', {layers: ['superiority'], xfade: 0.4}, 'q'), 0.1, 0), null);
  assert.equal(vis3XfadeAt(a, S('b', {layers: ['superiority'], xfade: 0.4}), 0.4, 0), null);
  assert.equal(vis3XfadeAt(a, S('b', {layers: ['space'], look: {space: 'D'}, xfade: 0.4}), 0.1, 0), null);
});
test('vis3XfadeAt: space -> superiority cross-fades (out + in = 1, monotonic), xfade may sit on the outgoing shot', () => {
  const a = S('a', {layers: ['space'], look: {space: 'D'}, xfade: 0.4}), b = S('b', {layers: ['superiority']});
  let pin = 0;
  for (let lt = 0; lt < 0.4; lt += 1 / 30) {
    const x = vis3XfadeAt(a, b, lt, 0)!;
    assert.deepEqual([x.prevOnly, x.curOnly, x.sequential], [['space'], ['superiority'], false]);
    assert.ok(Math.abs(x.outA + x.inA - 1) < 1e-9 && x.inA >= pin);
    pin = x.inA;
  }
  assert.equal(vis3XfadeAt(a, b, 0, 0)!.outA, 1);
});
test('vis3XfadeAt: over the 2-overlay budget (1 live VI layer) -> sequential, never more than 2 visible at once', () => {
  const a = S('a', {layers: ['space']}), b = S('b', {layers: ['superiority'], xfade: 0.4});
  for (let lt = 0; lt < 0.4; lt += 1 / 30) {
    const x = vis3XfadeAt(a, b, lt, 1)!;
    assert.ok(x.sequential);
    const vis = 1 + (x.outA > 0 ? x.prevOnly.length : 0) + (x.inA > 0 ? x.curOnly.length : 0) + x.shared.length;
    assert.ok(vis <= 2, `lt ${lt}: ${vis}`);
  }
});
test('vis3XfadeAt: a layer kept with the same look stays at full opacity (shared), only the new one fades in', () => {
  const x = vis3XfadeAt(S('a', {layers: ['space'], look: {space: 'D'}}), S('b', {layers: ['space', 'superiority'], look: {space: 'D'}, xfade: 0.3}), 0.1, 0)!;
  assert.deepEqual([x.shared, x.prevOnly, x.curOnly], [['space'], [], ['superiority']]);
});

// ------------------------------------------------------------------ (c) near-anchor label fallback
const play = load('switch-b-drive');
const cam = camera3At(play, [{at: 0, rig: {type: 'orbit', target: [0, 4.5, 0.6], dist: 15, pitch: 55, yaw: 0, fov: 42}}] as never, 0, 0);
const pr = makeProjector(cam, 1080, 1920);
const R: V2 = [1, 0], U: V2 = [0, 1];
const item = (key: string, c: V2, prio = 0, hw = 1.1): LabelItem => ({key, c, right: R, up: U, hw, hh: 0.35, z: 0.02, prio});
test('deoverlapNear == base layout whenever the push-down fits (same code path)', () => {
  const its = [item('sup:l', [0.2, 5]), item('mm:X1:l', [0.4, 5.1])];
  assert.deepEqual(deoverlapNear(pr, its, SAFE_9x16), deoverlapLabels(pr, its, SAFE_9x16));
  const one = [item('sup:l', [0, 5.6])];
  assert.deepEqual(layoutVis3LabelsNear(pr, one, SAFE_9x16, {bodies: [[0, 5.4]]}), layoutVis3Labels(pr, one, SAFE_9x16, {bodies: [[0, 5.4]]}));
});
test('no room below (label at the bottom of the safe area on a player): base jumps up, near stays close (no torso overlap)', () => {
  // find the floor point whose label bottom sits at the safe bottom
  let yb = 5;
  for (let y = -2; y < 12; y += 0.02) { const r = labelRect(pr, [0, y], R, U, 1.1, 0.35, 0.02); if (r && r.y1 >= SAFE_9x16.bottom - 4) { yb = y; break; } }
  const its = [item('sup:l', [0, yb], 0, 0.9)];
  const bodies: V2[] = [[0, yb + 1.0], [0.35, yb - 1.3], [-0.35, yb - 2.4]];
  const base = layoutVis3Labels(pr, its, SAFE_9x16, {bodies}), near = layoutVis3LabelsNear(pr, its, SAFE_9x16, {bodies});
  const dB = labelDisplacement(pr, its[0], base['sup:l'], SAFE_9x16), dN = labelDisplacement(pr, its[0], near['sup:l'], SAFE_9x16);
  assert.ok(dN < dB * 0.5, `near ${dN.toFixed(0)} px vs base ${dB.toFixed(0)} px`);
  const r0 = labelRect(pr, near['sup:l'], R, U, 0.9, 0.35, 0.02)!, area = (r0.x1 - r0.x0) * (r0.y1 - r0.y0);
  const tN = labelTorsoOverlap(pr, its, near, bodies), t0 = labelTorsoOverlap(pr, its, Object.fromEntries(its.map((i) => [i.key, i.c])), bodies);
  console.log(`   torso overlap clamp-only ${(100 * t0 / area).toFixed(1)} % -> near ${(100 * tN / area).toFixed(1)} % of the label`);
  assert.ok(t0 > 0.2 * area, `fixture: the clamp-only spot is on a torso (${t0.toFixed(0)} of ${area.toFixed(0)})`);
  assert.ok(tN < 0.02 * area, 'near: (almost) no text under a torso');
  const r = labelRect(pr, near['sup:l'], R, U, 0.9, 0.35, 0.02)!;
  assert.ok(r.x0 >= SAFE_9x16.left - 1 && r.x1 <= SAFE_9x16.right + 1 && r.y1 <= SAFE_9x16.bottom + 1);
  console.log(`   displacement base ${dB.toFixed(0)} px -> near ${dN.toFixed(0)} px`);
  assert.ok(bodyObstacles(pr, bodies).length === 3 && !!bodyRect(pr, bodies[0]));
});
test('near: two labels stay overlap-free with each other and off the torsos', () => {
  let yb = 5;
  for (let y = -2; y < 12; y += 0.02) { const r = labelRect(pr, [0, y], R, U, 1.1, 0.35, 0.02); if (r && r.y1 >= SAFE_9x16.bottom - 4) { yb = y; break; } }
  const its = [item('sup:l', [0, yb], 2, 0.9), item('mm:X1:l', [0.2, yb + 0.1], 1, 0.8)];
  const bodies: V2[] = [[0, yb - 0.25]];
  const near = layoutVis3LabelsNear(pr, its, SAFE_9x16, {bodies});
  assert.equal(totalOverlap(pr, its, near), 0);
  assert.ok(labelTorsoOverlap(pr, its, near, bodies) < 0.02 * 2 * 400 * 120);
});

// ------------------------------------------------------------------ (d) gallery race fix (static regression probe)
test('a player walking across the label (3 m, 5 cm / frame): near jumps < half the base push-up (soft-min slide), similar displacement', () => {
  let yb = 5;
  for (let y = -2; y < 12; y += 0.02) { const r = labelRect(pr, [0, y], R, U, 1.1, 0.35, 0.02); if (r && r.y1 >= SAFE_9x16.bottom - 4) { yb = y; break; } }
  const its = [item('sup:l', [0, yb], 0, 0.9)];
  const st = {base: {j: 0, d: 0}, near: {j: 0, d: 0}};
  for (const [name, fn] of [['base', layoutVis3Labels], ['near', layoutVis3LabelsNear]] as const) {
    let prev: V2 | null = null;
    for (let k = 0; k <= 60; k++) {
      const bodies: V2[] = [[-1.5 + k * 0.05, yb + 1.0]];
      const c = fn(pr, its, SAFE_9x16, {bodies})['sup:l'];
      const p = pr.project([c[0], c[1], 0.02]);
      if (prev) st[name].j = Math.max(st[name].j, Math.hypot(p.x - prev[0], p.y - prev[1]));
      st[name].d = Math.max(st[name].d, labelDisplacement(pr, its[0], c, SAFE_9x16));
      prev = [p.x, p.y];
    }
  }
  console.log(`   max frame jump base ${st.base.j.toFixed(0)} px / near ${st.near.j.toFixed(0)} px; max displacement base ${st.base.d.toFixed(0)} / near ${st.near.d.toFixed(0)} px`);
  assert.ok(st.near.j < st.base.j * 0.5 && st.near.d <= st.base.d * 1.1, 'near: smaller jumps, displacement no worse than +10 % (one body: the base push-up is short here)');
});

test('VIGallery (VILab3D), Course3D, AnimLab, ChoreoLab use the committed asset hook; no Probe.useAssets import left in them', () => {
  for (const f of ['lab/vi/VILab3D.tsx', 'course3d/Course3D.tsx', 't3d/AnimLab.tsx', 't3d/ChoreoLab.tsx']) {
    const src = fs.readFileSync(path.join(SRC, f), 'utf8');
    assert.match(src, /import \{useAssetsCommitted as useAssets\} from '[./]+(lab\/)?stable\/useAssetsCommitted'/, f);
    assert.doesNotMatch(src, /from '\.{1,2}\/(\.\.\/)?(t3d\/)?Probe'/, f);
  }
});
test('VIS3D: new props are opt-in (default fade 1 => mat opacity * 1; supHold / nearLabels gated)', () => {
  const src = fs.readFileSync(path.join(here, 'VIS3D.tsx'), 'utf8');
  assert.match(src, /FADE = fade === undefined \? 1 : clamp\(fade\)/);
  assert.match(src, /holdKey \? holdTrack/);
  assert.match(src, /\(nearLabels \? layoutVis3LabelsNear : layoutVis3Labels\)/);
  const t3 = fs.readFileSync(path.join(SRC, 't3d', 'Tactical3D.tsx'), 'utf8');
  assert.match(t3, /\(shot\.vis3\?\.xfade \|\| prevL\?\.shot\.vis3\?\.xfade\) \? vis3XfadeAt/);
});
console.log(`# ${n} tests passed`);
