// Visual Intelligence 2.0 analytics tests (plain asserts, no test framework):
//   cd template && node --experimental-strip-types src/lab/vi/analytics.test.mts
// Synthetic fixtures check each rule in isolation (positive AND negative); real plays check that the analytics agrees
// with what the play files themselves state (lmRoles, claims, marks), and that the hysteresis keeps states calm.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {analyse, attention, changes, closeout, passingLanes, prevStateAt, reachIn, rotationRoles, shotWindow, spacing, stableCat, stateAt,
  timeFor, viState, viTimeline, zoneOf} from './analytics.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const PLAYS = path.join(here, '..', '..', '..', 'tactical', 'plays');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(PLAYS, `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };

let synthN = 0;
type Spot = [number, number] | [[number, number], [number, number]]; // still, or moving from -> to over 0..2 s
const synth = (spots: Record<string, Spot>, holder = 'O1', extra: Partial<Play> = {}): Play => {
  const tracks: Play['tracks'] = {};
  for (const [id, s] of Object.entries(spots)) {
    if (Array.isArray(s[0])) { const [a, b] = s as [[number, number], [number, number]]; tracks[id] = [[0, a[0], a[1]], [2, b[0], b[1]]]; }
    else { const p = s as [number, number]; tracks[id] = [[0, p[0], p[1]], [2, p[0], p[1]]]; }
  }
  return {id: `synth-${++synthN}`, title: 'synth', duration: 2, marks: {},
    players: Object.keys(spots).map((id) => ({id, team: id[0] as 'O' | 'X', role: 'x', ...(id[0] === 'X' && spots['O' + id.slice(1)] ? {guards: 'O' + id.slice(1)} : {})})),
    tracks, ball: [{type: 'hold', player: holder, from: 0, to: 2}], ...extra};
};
const fixedHeading = (deg: Record<string, number>) => (_p: Play, id: string, _t: number, f: {players: Record<string, {facing: number}>}) =>
  deg[id] !== undefined ? (deg[id] * Math.PI) / 180 : f.players[id].facing;

// ---------------------------------------------------------------- kinematics
test('reachIn / timeFor are inverse and respect the speed cap', () => {
  assert.ok(Math.abs(reachIn(timeFor(3, 0), 0) - 3) < 1e-3);
  assert.ok(reachIn(5, 0) <= 6.5 * 5 + 1e-9);
  assert.equal(reachIn(0, 3), 0);
});

// ---------------------------------------------------------------- passing lanes
test('lane: defender standing IN the lane = closed', () => {
  const p = synth({O1: [0, 8], O2: [5, 8], X2: [2.5, 8.2]});
  const l = passingLanes(p, viState(p, 1)).find((x) => x.receiver === 'O2')!;
  assert.equal(l.status, 'closed'); assert.equal(l.by, 'X2');
});
test('lane: still defender 1.3 m off = threatened, 3 m off = available', () => {
  const a = synth({O1: [0, 8], O2: [5, 8], X2: [2.5, 9.3]});
  assert.equal(passingLanes(a, viState(a, 1))[0].status, 'threatened');
  const b = synth({O1: [0, 8], O2: [5, 8], X2: [2.5, 11]});
  assert.equal(passingLanes(b, viState(b, 1))[0].status, 'available');
});
test('lane: SAME spot, closing speed decides interceptable vs available', () => {
  const still = synth({O1: [0, 8], O2: [5, 8], X2: [2.5, 9.8]});
  assert.equal(passingLanes(still, viState(still, 1))[0].status, 'available');
  // moving toward the lane: at t = 1 he passes y = 9.8 heading down at ~3 m/s
  const moving = synth({O1: [0, 8], O2: [5, 8], X2: [[2.5, 11.8], [2.5, 7.8]]});
  const s = viState(moving, 1);
  assert.ok(Math.abs(s.pos.X2[1] - 9.8) < 0.05);
  const l = passingLanes(moving, s)[0];
  assert.equal(l.status, 'interceptable'); assert.ok(l.interceptAt);
});
test('lane: on-ball defender next to the passer does not close the lane', () => {
  const p = synth({O1: [0, 8], O2: [5, 8], X1: [0.35, 8.05]});
  assert.notEqual(passingLanes(p, viState(p, 1)).find((x) => x.receiver === 'O2')!.status, 'closed');
});
test('lane: actual pass comes from play.ball events, the others stay potential', () => {
  const p = synth({O1: [0, 8], O2: [5, 8], O3: [-5, 8]}, 'O1', {ball: [{type: 'hold', player: 'O1', from: 0, to: 1.2}, {type: 'pass', from: 'O1', to: 'O2', t0: 1.2, t1: 1.8}, {type: 'hold', player: 'O2', from: 1.8, to: 2}]});
  const ls = passingLanes(p, viState(p, 0.9));
  assert.equal(ls.find((l) => l.receiver === 'O2')!.actual, true);
  assert.equal(ls.find((l) => l.receiver === 'O3')!.actual, false);
  assert.equal(passingLanes(p, viState(p, 0.2)).some((l) => l.actual), false, 'too early to call it the actual pass');
});

// ---------------------------------------------------------------- attention (orientation)
test('attention: body orientation cone, labelled as orientation', () => {
  const p = synth({O1: [0, 8], O2: [5, 7], X2: [3, 5]});   // from X2: ball at 135 deg, man at 45 deg
  const a = attention(viState(p, 1, fixedHeading({X2: 135})))[0];
  assert.equal(a.label, 'ball-only'); assert.match(a.basis, /not gaze/);
  assert.equal(attention(viState(p, 1, fixedHeading({X2: 90})))[0].label, 'ball-and-man');
  assert.equal(attention(viState(p, 1, fixedHeading({X2: 0})))[0].label, 'man-only');
  assert.equal(attention(viState(p, 1, fixedHeading({X2: -90})))[0].label, 'neither');
});

// ---------------------------------------------------------------- shot window / closeout
test('shot window: geometric thresholds, never a probability', () => {
  const open = synth({O1: [0, 8], X1: [0, 5.5]});
  const w = shotWindow(viState(open, 1), 'O1');
  assert.equal(w.status, 'open'); assert.match(w.basis, /not a make probability/);
  const tight = synth({O1: [0, 8], X1: [0, 6.6]});
  assert.equal(shotWindow(viState(tight, 1), 'O1').status, 'tight');
  const cont = synth({O1: [0, 8], X1: [0, 7.3]});
  assert.equal(shotWindow(viState(cont, 1), 'O1').status, 'contested');
  // same distance as `open`, but sprinting at the shooter: the window shrinks
  const run = synth({O1: [0, 8], X1: [[0, 2.5], [0, 8.5]]});
  const s = viState(run, 1);
  assert.ok(Math.abs(s.pos.X1[1] - 5.5) < 0.05);
  assert.notEqual(shotWindow(s, 'O1').status, 'open');
});
test('closeout: time-to-contest grows with distance, reaction only when still', () => {
  const near = synth({O1: [0, 8], X1: [0, 6]});
  const far = synth({O1: [0, 8], X1: [0, 3]});
  const cn = closeout(near, viState(near, 1), 'X1', 'O1'), cf = closeout(far, viState(far, 1), 'X1', 'O1');
  assert.ok(cf.tContest > cn.tContest);
  assert.ok(Math.abs(cf.path[1][1] - 7) < 1e-6, 'contest spot contestM short of the shooter, on the defender side');
});

// ---------------------------------------------------------------- spacing
test('spacing: too-close pairs, zones, driving lanes', () => {
  const p = synth({O1: [0, 8.5], O2: [1.5, 8.2], O3: [-6.9, 1.0], X1: [0, 6.0]});
  const sp = spacing(viState(p, 1));
  assert.deepEqual(sp.tooClose.map((x) => `${x.a}-${x.b}`), ['O1-O2']);
  assert.equal(zoneOf([-6.9, 1.0]), 'L corner'); assert.equal(zoneOf([0, 3]), 'paint'); assert.equal(zoneOf([0, 8.5]), 'top');
  assert.equal(sp.drivingLanes.find((d) => d.name === 'rim')!.open, false, 'X1 sits on the rim line');
  const q = synth({O1: [0, 8.5], X1: [4, 9]});
  assert.equal(spacing(viState(q, 1)).drivingLanes.find((d) => d.name === 'rim')!.open, true);
});

// ---------------------------------------------------------------- hysteresis
test('stableCat: one-frame flicker is ignored, a persistent change is taken after the dwell', () => {
  const raw = ['a', 'a', 'b', 'a', 'a', 'b', 'b', 'b', 'b', 'b', 'b', 'b', null, 'b', 'b'];
  const out = stableCat(raw, 30, 0.2, 0.3);
  assert.equal(out[2], 'a'); assert.equal(out[3], 'a');
  assert.equal(out[10], 'b'); assert.equal(out[12], 'b'); assert.equal(changes(out), 1);
});

// ---------------------------------------------------------------- real plays
test('lab-lm-right: X4 = LOW MAN, X3 = SPLIT (matches play.lmRoles), 2v1 behind the help', () => {
  const p = load('lab-lm-right');
  const roles = (p as unknown as {lmRoles: Record<string, string>}).lmRoles;
  assert.match(roles.X4, /LOW MAN/); assert.match(roles.X3, /SPLIT/);
  for (const t of [p.marks.SPLIT_SET + 0.05, p.marks.FORK, p.marks.PASS_WING - 0.1]) {
    const a = analyse(p, t);
    const r = Object.fromEntries(a.roles.map((x) => [x.defender, x.roles]));
    assert.ok(r.X4.includes('low-man'), `t=${t} X4 ${r.X4}`);
    assert.ok(r.X3.includes('split'), `t=${t} X3 ${r.X3}`);
    assert.ok(!r.X3.includes('guess'));
    assert.equal(a.adv.weakZone.label, '2v1');
    assert.deepEqual([...a.adv.weakZone.def], ['X3']);
  }
});
test('lab-lm-wrong: X3 GUESSES before the pass (moves to the corner while the ball is held)', () => {
  const p = load('lab-lm-wrong');
  const r = analyse(p, p.marks.PASS_WING - 0.1).roles.find((x) => x.defender === 'X3')!;
  assert.ok(r.roles.includes('guess'), r.roles.join(','));
  assert.equal(r.primary, 'guess');
  // timeline: the guess is a stable state, not a flicker
  const tl = viTimeline(p, 30);
  const seq = tl.tracks['role:X3'].filter((v, i, a) => i === 0 || v !== a[i - 1]);
  assert.ok(seq.indexOf('split') >= 0 && seq.indexOf('guess') > seq.indexOf('split'), `story split -> guess, got ${seq.join(' > ')}`);
  assert.ok(changes(tl.tracks['role:X3']) <= 6, `X3 role changes ${changes(tl.tracks['role:X3'])}`);
});
test('Last Man right vs wrong: closeout in time vs late, shot window contested vs open', () => {
  const R = load('lab-lm-right'), W = load('lab-lm-wrong');
  const tc = R.marks.WING_CATCH - 0.3;
  const cr = analyse(R, tc).closeout!, cw = analyse(W, tc).closeout!;
  assert.equal(cr.defender, 'X3'); assert.equal(cw.defender, 'X3'); assert.equal(cr.shooter, 'O3');
  assert.equal(cr.late, false); assert.equal(cw.late, true);
  assert.ok(cw.tContest > cr.tContest);
  const after = R.marks.WING_CATCH + 0.3;
  assert.notEqual(analyse(R, after).shot!.status, 'open');
  assert.equal(analyse(W, after).shot!.status, 'open');
  assert.ok(analyse(W, after).adv.late.some((l) => l.defender === 'X3'));
  // lm-right note: "NO X-out (the assignments do not cross)"
  for (let t = 0; t <= R.duration; t += 0.1) assert.ok(!analyse(R, t).roles.some((x) => x.roles.includes('x-out')), `x-out at ${t}`);
});
test('lab-lm-right: the actual pass is O2 -> O3 (play.ball), lane not blocked under the overhead arc', () => {
  const p = load('lab-lm-right');
  const l = analyse(p, p.marks.PASS_WING + 0.3).lanes.find((x) => x.actual)!;
  assert.equal(l.passer, 'O2'); assert.equal(l.receiver, 'O3'); assert.notEqual(l.status, 'closed');
});
test('horns-rp-a-help: X4 tags the roll (claim "near X4 O5 at kickOut") and leaves O4 open for three', () => {
  const p = load('horns-rp-a-help');
  const a = analyse(p, p.marks.kickOut - 0.1);
  const x4 = a.roles.find((x) => x.defender === 'X4')!;
  assert.ok(x4.roles.includes('tag'), x4.roles.join(','));
  assert.ok(a.adv.committedHelp.some((c) => c.defender === 'X4' && c.leftMan === 'O4'));
  const rel = analyse(p, p.marks.popRelease - 0.05);
  assert.equal(rel.shot!.shooter, 'O4');
  assert.ok(rel.shot!.d >= 1.8, `claim open >= 1.8 m, got ${rel.shot!.d}`);
  const co = analyse(p, p.marks.popCatch).closeout!;
  assert.equal(co.defender, 'X4'); assert.equal(co.late, true);
});
test('spain-d-drop: ball screen crowds O1/O5, the drop big helps on the line, O1 open at the release', () => {
  const p = load('spain-d-drop');
  const a = analyse(p, p.marks.ballscreen + 0.3);
  assert.ok(a.spacing.tooClose.some((x) => x.a === 'O1' && x.b === 'O5'));
  assert.ok(a.roles.find((x) => x.defender === 'X5')!.roles.includes('help'));
  const rel = analyse(p, p.marks.release - 0.05);
  assert.equal(rel.shot!.shooter, 'O1'); assert.equal(rel.shot!.status, 'open');
});
test('timeline: hysteresis keeps every entity calm (< 1 change per second on average) and fades are bounded', () => {
  for (const id of ['horns-rp-a-help', 'spain-d-drop', 'lab-lm-right', 'lab-lm-wrong']) {
    const p = load(id);
    const tl = viTimeline(p, 30);
    for (const [k, tr] of Object.entries(tl.tracks)) {
      assert.ok(changes(tr) <= Math.max(3, p.duration * 1.0), `${id} ${k} changes ${changes(tr)}`);
      // no state shorter than the dwell (except at the very start)
      let run = 1;
      for (let i = 1; i < tr.length; i++) { if (tr[i] === tr[i - 1]) run++; else { if (i - run > 0) assert.ok(run >= 6, `${id} ${k} run ${run} at ${i}`); run = 1; } }
    }
    for (let t = 0; t <= p.duration; t += 0.37) { const s = stateAt(tl, 'role:X4', t); assert.ok(s.alpha >= 0 && s.alpha <= 1); }
  }
});
test('roles API: rotationRoles is a pure function of the state', () => {
  const p = load('lab-lm-right');
  const s = viState(p, 2.3);
  assert.deepEqual(rotationRoles(p, s), rotationRoles(p, s));
});
test('prevStateAt (integ3 ringFade): outgoing state fades 1 -> 0 over fout after a state-to-state change, continuous with the new fade-in', () => {
  const tl = {hz: 30, n: 60, ticks: [], tracks: {k: [...Array(20).fill('low-man'), ...Array(25).fill('recover'), ...Array(15).fill(null)]}} as unknown as Parameters<typeof prevStateAt>[0];
  assert.equal(prevStateAt(tl, 'k', 10 / 30), null);                 // inside the first run: nothing outgoing
  const a0 = prevStateAt(tl, 'k', 20 / 30);                           // the change frame: old ring fully on, new at 0
  assert.deepEqual(a0, {prev: 'low-man', alpha: 1});
  assert.equal(stateAt(tl, 'k', 20 / 30).alpha, 0);
  const a3 = prevStateAt(tl, 'k', 23 / 30)!;
  assert.ok(Math.abs(a3.alpha - (1 - 0.1 / 0.25)) < 1e-9 && a3.prev === 'low-man');
  // sum of old + new alpha stays ~1 during the cross-fade (fin = fout = 0.25 s)
  for (let f = 20; f < 28; f++) { const o = prevStateAt(tl, 'k', f / 30)?.alpha ?? 0; assert.ok(Math.abs(o + stateAt(tl, 'k', f / 30).alpha - 1) < 1e-9, `f${f}`); }
  assert.equal(prevStateAt(tl, 'k', 28 / 30), null);                 // 8 frames later: gone (7.5-frame fade)
  assert.equal(prevStateAt(tl, 'k', 50 / 30), null);                 // state -> null is handled by stateAt fade-out, not here
  assert.equal(prevStateAt(tl, 'missing', 1), null);
});
test('prevStateAt on a real play: X4 LOW MAN -> RECOVER in lab-lm-right-v2 is reported, deterministic', () => {
  const p = load('lab-lm-right-v2');
  const tl = viTimeline(p, 30);
  const tr = tl.tracks['role:X4'];
  const i = tr.findIndex((v, k) => k > 0 && v === 'recover' && tr[k - 1] === 'low-man');
  assert.ok(i > 0, 'X4 low-man -> recover change exists');
  const r = prevStateAt(tl, 'role:X4', (i + 2) / 30);
  assert.equal(r?.prev, 'low-man');
  assert.deepEqual(prevStateAt(tl, 'role:X4', (i + 2) / 30), r);
});
console.log(`\n${n} tests passed`);
