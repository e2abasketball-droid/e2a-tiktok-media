// Visual Intelligence 2.x (Wave C vi2) tests: screens, PnR coverage, spacing rules, rotation sequence, overlay budget,
// label de-overlap (plain asserts):   cd template && node --experimental-strip-types src/lab/vi/analytics2.test.mts
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {changes, prevStateAt, viState} from './analytics.ts';
import type {VITimeline} from './analytics.ts';
import type {BudgetLayer} from './analytics2.ts';
import {budgetAt, budgetTrack, pickBudget, pnrReads, rotationChain, rotationEvents, screensOf, spacingCheck, vi2Timeline} from './analytics2.ts';
import {bodyRect, deoverlapLabels, labelRect, layoutOrder, rectOverlap, totalOverlap} from './labelLayout.ts';
import type {LabelItem} from './labelLayout.ts';
import {makeProjector, SAFE_9x16} from '../project3d.ts';
import type {Cam3} from '../../t3d/camera3d.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const PLAYS = path.join(here, '..', '..', '..', 'tactical', 'plays');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(PLAYS, `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };

let synthN = 0;
type Key = [number, number, number];
/** players with keyframe tracks [t, x, y]; X<k> guards O<k> */
const synth = (tracks: Record<string, Key[]>, ball: Play['ball'], duration = 3): Play => ({
  id: `vi2-synth-${++synthN}`, title: 'synth', duration, marks: {},
  players: Object.keys(tracks).map((id) => ({id, team: id[0] as 'O' | 'X', role: 'x', ...(id[0] === 'X' && tracks['O' + id.slice(1)] ? {guards: 'O' + id.slice(1)} : {})})),
  tracks: tracks as unknown as Play['tracks'], ball});
const still = (x: number, y: number, d = 3): Key[] => [[0, x, y], [d, x, y]];
const hold = (p: string, d = 3): Play['ball'] => [{type: 'hold', player: p, from: 0, to: d}] as Play['ball'];

// ---------------------------------------------------------------- screens
test('screen: still screener next to the handler\'s defender = BALL SCREEN, go when the handler moves', () => {
  const p = synth({O1: [[0, 0, 9.5], [1.0, 0, 9.5], [2.0, -2.5, 8.5], [3, -3.5, 7]], O5: still(-0.6, 8.5), X1: still(0.1, 8.6), X5: still(-0.8, 6.0)}, hold('O1'));
  const sc = screensOf(p);
  assert.equal(sc.length, 1);
  assert.equal(sc[0].kind, 'ball'); assert.equal(sc[0].screener, 'O5'); assert.equal(sc[0].user, 'O1'); assert.equal(sc[0].screenerDef, 'X5');
  assert.equal(sc[0].tSet, 0); assert.ok(sc[0].tGo > 0.9 && sc[0].tGo < 1.3, `go ${sc[0].tGo}`);
});
test('screen: negatives - screener 3 m from the defender, or still moving through, is not a screen', () => {
  const far = synth({O1: still(0, 9.5), O5: still(-3.0, 8.5), X1: still(0.1, 8.6)}, hold('O1'));
  assert.equal(screensOf(far).length, 0);
  const moving = synth({O1: still(0, 9.5), O5: [[0, -4, 8.5], [3, 4, 8.5]], X1: still(0.1, 8.6)}, hold('O1'));
  assert.equal(screensOf(moving).length, 0, 'a screener running past at 2.7 m/s is not set');
});
test('screen: off-ball screen = still screener on the defender of a CUTTER (not the ball handler)', () => {
  const p = synth({O1: still(5, 8), O3: [[0, -5, 3], [3, 1, 6]], O4: still(-2.5, 4.4), X3: [[0, -4.6, 3.2], [3, 0.2, 5.6]], X1: still(4.5, 7)}, hold('O1'));
  const sc = screensOf(p);
  assert.ok(sc.some((s) => s.kind === 'off-ball' && s.screener === 'O4' && s.user === 'O3'), JSON.stringify(sc));
  assert.ok(!sc.some((s) => s.kind === 'ball'));
});
test('screen: real plays - spain-d-drop ball screen O5>O1, bxe-a-trail off-ball O4>O3, lab-lm-right none', () => {
  assert.ok(screensOf(load('spain-d-drop')).some((s) => s.kind === 'ball' && s.screener === 'O5' && s.user === 'O1'));
  assert.ok(screensOf(load('bxe-a-trail')).some((s) => s.kind === 'off-ball' && s.screener === 'O4' && s.user === 'O3'));
  assert.equal(screensOf(load('lab-lm-right')).length, 0);
});

// ---------------------------------------------------------------- PnR coverage
const cov = (id: string) => pnrReads(load(id)).find((r) => r.coverage)?.coverage ?? null;
test('PnR coverage: one canonical play per coverage is named correctly (E2A Learn E2AL-004 set)', () => {
  assert.equal(cov('e2al4-drop-good'), 'drop');
  assert.equal(cov('e2al4-hedge-good'), 'hedge');
  assert.equal(cov('e2al4-switch-good'), 'switch');
  assert.equal(cov('e2al4-ice-good'), 'ice');
  assert.equal(cov('e2al4-blitz-good'), 'blitz');
});
test('PnR coverage: independent plays (other generators / episodes) agree with their titles', () => {
  const expect: Record<string, string> = {'spain-d-drop': 'drop', 'ram-a-drop': 'drop', 'ram-v2-a-drop': 'drop', 'e2al3-c5-drop': 'drop',
    'ram-b-blitz': 'blitz', 'ram-v2-b-blitz': 'blitz', 'iq02-beat-the-blitz': 'blitz', 'e2al3-c5-hedge': 'hedge', 'e2al34-hedge': 'hedge',
    'spain-e-switch': 'switch', 'e2al3-c5-switch': 'switch', 'lab-board-pnr-switch-or-drop-a': 'switch', 'v4-ice-contain': 'ice', 'v4-ice-reject': 'ice'};
  const miss = Object.entries(expect).filter(([id, c]) => cov(id) !== c).map(([id, c]) => `${id}: ${cov(id)} != ${c}`);
  assert.deepEqual(miss, []);
});
test('PnR coverage: negatives - drop is not hedge, ice needs a side PnR + top side, no screen = no read', () => {
  const d = pnrReads(load('e2al4-drop-good'))[0];
  assert.notEqual(d.coverage, 'hedge'); assert.ok(d.feats.deep >= 1.2 && d.feats.both === 0);
  const ib = pnrReads(load('e2al4-ice-bad'))[0];       // X1 did not take the top side: the handler went middle
  assert.notEqual(ib.coverage, 'ice'); assert.ok(ib.feats.top < 0);
  assert.equal(pnrReads(load('lab-lm-right')).length, 0);
  assert.match(d.basis, /not a probability/);
  assert.ok(pnrReads(load('e2al4-blitz-good')).every((r) => !('probability' in r) && !('confidence' in r)), 'labels only, no probability field');
});

// ---------------------------------------------------------------- spacing rules
test('spacing rules: corners occupied (weak-side corner when the ball is on a side)', () => {
  const ok = synth({O1: still(5, 7), O2: still(-6.7, 1.0), O3: still(0, 9.5), X1: still(4.5, 6)}, hold('O1'));
  const a = spacingCheck(ok, viState(ok, 1));
  assert.equal(a.checks.find((c) => c.id === 'corners')!.pass, true); assert.deepEqual(a.required, ['L']);
  const bad = synth({O1: still(5, 7), O2: still(-4.5, 5.5), O3: still(0, 9.5), X1: still(4.5, 6)}, hold('O1'));
  const b = spacingCheck(bad, viState(bad, 1));
  assert.equal(b.checks.find((c) => c.id === 'corners')!.pass, false); assert.ok(b.empty.includes('L'));
  assert.match(b.basis, /not a score or probability/);
});
test('spacing rules: on a drive, an off-ball player near the driver must move (STATIC flagged), a drifting one passes', () => {
  const fast: Key[] = [[0, 2, 9], [1.6, 0.6, 2.4]];   // ~4.2 m/s at the rim
  const stat = synth({O1: [...fast, [3, 0.6, 2.4]], O2: still(-1.8, 6.5), O3: still(6.7, 1), X1: still(4, 9)}, hold('O1'));
  const s1 = spacingCheck(stat, viState(stat, 0.8));
  assert.equal(s1.driving, true); assert.deepEqual(s1.static, ['O2']); assert.equal(s1.checks.find((c) => c.id === 'drive-adjust')!.pass, false);
  const drift = synth({O1: [...fast, [3, 0.6, 2.4]], O2: [[0, -1.8, 6.5], [3, -6, 4]], O3: still(6.7, 1), X1: still(4, 9)}, hold('O1'));
  assert.deepEqual(spacingCheck(drift, viState(drift, 0.8)).static, []);
  const noDrive = synth({O1: still(2, 9), O2: still(-1.8, 6.5), O3: still(6.7, 1)}, hold('O1'));
  const s3 = spacingCheck(noDrive, viState(noDrive, 1));
  assert.equal(s3.driving, false); assert.equal(s3.checks.find((c) => c.id === 'drive-adjust')!.na, true);
});
test('spacing rules: the screener + handler pair is not "crowded" during the screen; the same pair without a screen is', () => {
  const p = synth({O1: [[0, 0, 9.5], [1.0, 0, 9.5], [3, -3, 8]], O5: still(-0.6, 8.5), X1: still(0.1, 8.6), O2: still(-6.7, 1), O3: still(6.7, 1)}, hold('O1'));
  assert.equal(spacingCheck(p, viState(p, 0.5)).crowded.length, 0);
  assert.equal(spacingCheck(p, viState(p, 0.5), []).crowded.length, 1, 'without the screen event the pair is crowded');
});
test('spacing rules on real plays: e2al7-mid-static stays STATIC longer than e2al7-mid-reloc (which relocates)', () => {
  const dur = (id: string) => { const tl = vi2Timeline(load(id)); return Object.keys(tl.tracks).filter((k) => k.startsWith('static:')).reduce((s, k) => s + tl.tracks[k].filter(Boolean).length / tl.hz, 0); };
  const a = dur('e2al7-mid-static'), b = dur('e2al7-mid-reloc');
  assert.ok(a > b + 0.3, `static ${a.toFixed(2)} s vs reloc ${b.toFixed(2)} s`);
});

// ---------------------------------------------------------------- rotation sequence
test('rotations: horns-rp-a-help = X4 TAG on the roller (then the help), horns-rp-b-stay has no tag', () => {
  const a = rotationEvents(load('horns-rp-a-help'));
  assert.ok(a.some((e) => e.defender === 'X4' && e.role === 'tag' && e.target === 'O5'));
  assert.match(rotationChain(a), /X4 TAG/);
  assert.ok(!rotationEvents(load('horns-rp-b-stay')).some((e) => e.role === 'tag'));
});
test('rotations: e2al9-xout = TAG then X-OUT in that order; e2al4-hedge-good low man tags, hedge-notag does not', () => {
  const x = rotationEvents(load('e2al9-xout'));
  const tag = x.find((e) => e.role === 'tag'), xo = x.find((e) => e.role === 'x-out');
  assert.ok(tag && xo && tag.t < xo.t, JSON.stringify(x));
  assert.equal(xo!.target, 'O4');
  assert.ok(rotationEvents(load('e2al4-hedge-good')).some((e) => e.role === 'tag' && e.target === 'O5'));
  assert.ok(!rotationEvents(load('e2al4-hedge-notag')).some((e) => e.role === 'tag'));
});

// ---------------------------------------------------------------- overlay budget
test('budget: pickBudget keeps at most 2, by priority, and keeps a still-active previous pick (sticky)', () => {
  assert.deepEqual(pickBudget(['attention', 'pnr', 'closeout', 'lanes'], []), ['pnr', 'closeout']);
  assert.deepEqual(pickBudget(['roles', 'lanes', 'shot'], ['roles', 'lanes']), ['roles', 'lanes'], 'sticky: shot (6) does not replace lanes (6)');
  assert.deepEqual(pickBudget(['attention', 'lanes', 'pnr'], ['lanes', 'attention']), ['pnr', 'lanes'], 'pnr (9) preempts attention (3)');
  assert.deepEqual(pickBudget(['pnr', 'lanes'], ['lanes', 'attention']), ['pnr', 'lanes'], 'freed slot goes to the best');
  assert.deepEqual(pickBudget([], ['lanes']), []);
  assert.equal(pickBudget(['a' as BudgetLayer, 'pnr', 'roles', 'shot'], [], 1).length, 1);
  assert.deepEqual(pickBudget(['attention', 'pnr'], [], 2, {attention: 99}), ['attention', 'pnr'], 'per-shot priority override');
});
test('budget on a real play: never more than 2 layers, each layer switches rarely, fades bounded', () => {
  const p = load('e2al4-hedge-good');
  const req: BudgetLayer[] = ['screen', 'pnr', 'roles', 'rotations', 'lanes', 'attention', 'corners'];
  const bt = budgetTrack(p, req, 2);
  assert.ok(bt.picks.every((x) => x.length <= 2));
  const r = pnrReads(p)[0];
  assert.ok(bt.picks[Math.round((r.screen.tGo + 0.5) * 30)].includes('pnr'), 'the coverage owns a slot 0.5 s after the go');
  for (const l of req) assert.ok(changes(bt.picks.map((x) => (x.includes(l) ? 'on' : null))) <= 6, `${l} switches too often`);
  for (let t = 0; t <= p.duration; t += 0.1) { const b = budgetAt(bt, t); assert.ok(b.every((x) => x.alpha > 0 && x.alpha <= 1)); assert.ok(b.filter((x) => x.alpha > 0.999).length <= 2); }
});

// ---------------------------------------------------------------- label de-overlap
const CAM: Cam3 = {pos: [0, -14, 17], target: [0, 5.5, 0.5], up: [0, 0, 1], fov: 55} as Cam3;
const item = (key: string, c: [number, number], prio = 0, hw = 1.0, hh = 0.32): LabelItem => ({key, c, right: [1, 0], up: [0, 1], hw, hh, z: 0.018, prio});
test('de-overlap: two labels on the same floor spot (RECOVER over LOW MAN) end with zero overlap, order by priority', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  const its = [item('role:X2:l', [-2, 3], 7), item('role:X4:l', [-1.8, 3.1], 7), item('shot:O3:l', [-2.2, 2.9], 6)];
  const before = totalOverlap(pr, its, Object.fromEntries(its.map((i) => [i.key, i.c])));
  const pos = deoverlapLabels(pr, its, SAFE_9x16);
  assert.ok(before > 1000, `fixture overlaps (${before})`);
  assert.ok(totalOverlap(pr, its, pos) < 1, `after ${totalOverlap(pr, its, pos)}`);
  assert.deepEqual(pos['role:X2:l'], its[0].c, 'the first label in the fixed order does not move');
  assert.deepEqual(layoutOrder(its).map((i) => i.key), ['role:X2:l', 'role:X4:l', 'shot:O3:l']);
});
test('de-overlap: deterministic and independent of input order; non-overlapping labels untouched', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  const its = [item('a', [-2, 3], 5), item('b', [-1.9, 3.05], 5), item('c', [4, 8], 1)];
  const p1 = deoverlapLabels(pr, its, SAFE_9x16), p2 = deoverlapLabels(pr, its.slice().reverse(), SAFE_9x16);
  assert.deepEqual(p1, p2);
  assert.deepEqual(p1.c, its[2].c);
});
test('de-overlap: temporal stability - a label sliding across another never jumps (max step << label height)', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  let prev: {x: number; y: number} | null = null, maxStep = 0, maxOv = 0;
  const N = 120;
  for (let i = 0; i <= N; i++) {
    const x = -5 + (10 * i) / N;                     // label B slides 10 m (~1 m/s at 30 fps over 4 s... 12 px/frame raw)
    const its = [item('A', [0, 4], 8), item('B', [x, 4.15 + 0.3 * Math.sin(i / 9)], 3)];
    const pos = deoverlapLabels(pr, its, SAFE_9x16);
    const q = pr.project([pos.B[0], pos.B[1], 0.018]);
    const raw = pr.project([x, 4.15 + 0.3 * Math.sin(i / 9), 0.018]);
    if (prev) maxStep = Math.max(maxStep, Math.abs(q.y - prev.y - (raw.y - (prev as {ry?: number}).ry!)));
    prev = {x: q.x, y: q.y, ...{ry: raw.y}} as {x: number; y: number};
    const rA = labelRect(pr, pos.A, [1, 0], [0, 1], 1.0, 0.32, 0.018)!, rB = labelRect(pr, pos.B, [1, 0], [0, 1], 1.0, 0.32, 0.018)!;
    maxOv = Math.max(maxOv, rectOverlap(rA, rB));
  }
  const h = (() => { const r = labelRect(pr, [0, 4], [1, 0], [0, 1], 1.0, 0.32, 0.018)!; return r.y1 - r.y0; })();
  console.log(`#   de-overlap sweep: max extra step ${maxStep.toFixed(1)} px/frame, label height ${h.toFixed(1)} px, max overlap ${maxOv.toFixed(0)} px2`);
  assert.ok(maxStep < h * 0.5, `max extra step ${maxStep.toFixed(1)} px vs label height ${h.toFixed(1)} px`);
  assert.ok(maxOv < h * 40, `residual overlap during the ramp is small (${maxOv.toFixed(0)} px2)`);
});
test('de-overlap: no room below the safe area -> the label goes above instead, still no overlap', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  const r = labelRect(pr, [0, 0.4], [1, 0], [0, 1], 1, 0.32, 0.018)!;
  const safe = {...SAFE_9x16, bottom: r.y1 + 4};
  const its = [item('A', [0, 0.4], 8), item('B', [0.1, 0.45], 2)];
  const pos = deoverlapLabels(pr, its, safe, {clamp: false});
  assert.ok(totalOverlap(pr, its, pos) < 1);
  assert.ok(pr.project([pos.B[0], pos.B[1], 0.018]).y < pr.project([pos.A[0], pos.A[1], 0.018]).y, 'B above A');
});

// ---------------------------------------------------------------- Wave F: player bodies as de-overlap obstacles
test('avoidPlayers: a label on a player body is pushed in front of his feet (0 overlap); no obstacles = identical output', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  const body = bodyRect(pr, [1.0, 5.0])!;
  assert.ok(body.y1 - body.y0 > body.x1 - body.x0, 'standing body is taller than wide on screen');
  // label centred on the body's chest on screen: unproject the middle of the body rect to the floor
  const c = pr.unproject((body.x0 + body.x1) / 2, (body.y0 + body.y1) / 2, 0.018)!;
  const its = [item('closeout:X1>O1:l', c, 8, 1.0, 0.25), item('far', [-5, 2], 1)];
  const r0 = labelRect(pr, c, [1, 0], [0, 1], 1.0, 0.25, 0.018)!;
  assert.ok(rectOverlap(r0, body) > 500, 'fixture: label on the body');
  const plain = deoverlapLabels(pr, its, SAFE_9x16);
  assert.deepEqual(deoverlapLabels(pr, its, SAFE_9x16, {}), plain);
  assert.deepEqual(deoverlapLabels(pr, its, SAFE_9x16, {obstacles: []}), plain);
  const av = deoverlapLabels(pr, its, SAFE_9x16, {obstacles: [body]});
  const r1 = labelRect(pr, av['closeout:X1>O1:l'], [1, 0], [0, 1], 1.0, 0.25, 0.018)!;
  assert.ok(rectOverlap(r1, body) < 1, `overlap after ${rectOverlap(r1, body)}`);
  assert.ok(r1.y0 >= body.y1, 'label below (in front of) the feet');
  assert.deepEqual(av.far, plain.far, 'labels away from bodies are untouched');
});
test('avoidPlayers: a body walking through a label pushes it continuously (no frame jump)', () => {
  const pr = makeProjector(CAM, 1080, 1920);
  const lab = item('L', [0, 4], 5);
  const h = (() => { const r = labelRect(pr, [0, 4], [1, 0], [0, 1], 1.0, 0.32, 0.018)!; return r.y1 - r.y0; })();
  const y0 = pr.project([0, 4, 0.018]).y;
  let prev: number | null = null, maxStep = 0, maxPush = 0;
  for (let i = 0; i <= 120; i++) {
    const b = bodyRect(pr, [-4 + (8 * i) / 120, 4.1])!;     // standing on the label: the body covers it while passing
    const pos = deoverlapLabels(pr, [lab], SAFE_9x16, {obstacles: [b]});
    const y = pr.project([pos.L[0], pos.L[1], 0.018]).y;
    if (prev !== null) maxStep = Math.max(maxStep, Math.abs(y - prev));
    maxPush = Math.max(maxPush, y - y0);
    prev = y;
  }
  console.log(`#   avoidPlayers sweep: max push ${maxPush.toFixed(1)} px, max label step ${maxStep.toFixed(1)} px/frame (label height ${h.toFixed(1)} px)`);
  assert.ok(maxPush > h * 0.5, `the body really pushes the label (${maxPush.toFixed(1)} px)`);
  assert.ok(maxStep < h * 0.5, `step ${maxStep.toFixed(1)}`);
});
// ---------------------------------------------------------------- Wave F: ringFade on screen / corner tracks
test('ringFade (screen, corner): prevStateAt reports the outgoing state on real vi2 tracks (ddtr-a-roll), deterministic', () => {
  const p = load('ddtr-a-roll');
  const tl2 = vi2Timeline(p, 30) as unknown as VITimeline;
  const find = (k: string, a: string, b: string) => { const tr = tl2.tracks[k]; return tr.findIndex((v, i) => i > 0 && v === b && tr[i - 1] === a); };
  const iS = find('screen:O5>O1', 'approach', 'set'), iC = find('corner:L', 'empty', 'filled');
  assert.ok(iS > 0 && iC > 0, `transitions exist (${iS}, ${iC})`);
  for (const [k, i, prev] of [['screen:O5>O1', iS, 'approach'], ['corner:L', iC, 'empty']] as const) {
    assert.deepEqual(prevStateAt(tl2, k, i / 30), {prev, alpha: 1});
    const mid = prevStateAt(tl2, k, (i + 3) / 30)!;
    assert.ok(mid.prev === prev && mid.alpha > 0 && mid.alpha < 1);
    assert.deepEqual(prevStateAt(tl2, k, (i + 3) / 30), mid);
    assert.equal(prevStateAt(tl2, k, (i + 8) / 30), null);
  }
});

console.log(`# ${n} tests passed`);
