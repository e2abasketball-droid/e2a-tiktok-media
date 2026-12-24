// vis3 analytics tests (plain asserts, no framework):
//   cd template && node --experimental-strip-types src/lab/vis3/vis3.test.mts
// Synthetic fixtures check each rule in isolation (positive AND negative); real plays check agreement with what the play
// files themselves state (switch in defAssign, bodies, help-late note), determinism and flicker (stable tracks).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {viState, changes} from '../vi/analytics.ts';
import {SP, arrival, contours, marginAt, openArea, pockets, runTime, spaceDelta, spaceField} from './space.ts';
import {advantageWindow, cutSpace, cutsOf, gaugeTrack, influenceCones, mismatches, positioningErrors, screenWedge, superiority,
  vis3Timeline, wedgePhase, assignedAt, drivesOf} from './layers.ts';
import {screensOf} from '../vi/analytics2.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const PLAYS = path.join(here, '..', '..', '..', 'tactical', 'plays');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(PLAYS, `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };

let synthN = 0;
type Spot = [number, number] | [[number, number], [number, number]];
const synth = (spots: Record<string, Spot>, holder = 'O1', extra: Record<string, unknown> = {}, dur = 2): Play => {
  const tracks: Play['tracks'] = {};
  for (const [id, s] of Object.entries(spots)) {
    if (Array.isArray(s[0])) { const [a, b] = s as [[number, number], [number, number]]; tracks[id] = [[0, a[0], a[1]], [dur, b[0], b[1]]]; }
    else { const p = s as [number, number]; tracks[id] = [[0, p[0], p[1]], [dur, p[0], p[1]]]; }
  }
  return {id: `vis3-synth-${++synthN}`, title: 'synth', duration: dur, marks: {},
    players: Object.keys(spots).map((id) => ({id, team: id[0] as 'O' | 'X', role: 'x', ...(id[0] === 'X' && spots['O' + id.slice(1)] ? {guards: 'O' + id.slice(1)} : {})})),
    tracks, ball: [{type: 'hold', player: holder, from: 0, to: dur}], ...extra} as Play;
};
const flat = (play: Play, t: number) => viState(play, t, (_p, id, _t, f) => f.players[id].facing);

// ---------------------------------------------------------------- space field
test('runTime is continuous, monotonic and capped at vmax', () => {
  const tA = SP.vmax / SP.accel, dA = 0.5 * SP.accel * tA * tA;
  assert.ok(Math.abs(runTime(dA - 1e-6) - runTime(dA + 1e-6)) < 1e-4);
  assert.ok(runTime(10) > runTime(5) && runTime(5) > runTime(1));
  assert.ok(Math.abs((runTime(20) - runTime(19)) - 1 / SP.vmax) < 1e-9);
});
test('arrival: a player already running toward a point gets there sooner than one running away', () => {
  assert.ok(arrival([0, 5], [4, 0], [3, 5]) < arrival([0, 5], [-4, 0], [3, 5]));
});
test('space field: the offence owns the space around an unguarded attacker, the defence around its defender', () => {
  const p = synth({O1: [0, 7.5], O2: [5.5, 4], X1: [0, 6.5], X2: [-2, 3]});
  const f = spaceField(flat(p, 1));
  assert.ok(marginAt(f, [5.5, 4]) > 0.5, 'open wing');
  assert.ok(marginAt(f, [-2, 3]) < -0.5, 'defender spot');
  const pk = pockets(f);
  assert.ok(pk.length >= 1 && pk[0].owner === 'O2', `largest pocket owned by O2, got ${pk[0]?.owner}`);
  assert.ok(pk[0].key.startsWith('pocket:R'), pk[0].key);
});
test('space field: removing a defender only ever ADDS offence space (exclude)', () => {
  const p = synth({O1: [0, 7.5], O2: [5.5, 4], X1: [0, 6.5], X2: [4.5, 4.2]});
  const s = flat(p, 1);
  assert.ok(openArea(spaceField(s, 0.25, ['X2'])) > openArea(spaceField(s)) + 2);
});
test('space delta: a defender sprinting away opens space behind him (gained > 0, lost ~ 0 there)', () => {
  const p = synth({O1: [0, 7.5], O2: [5.5, 4], X1: [0, 6.5], X2: [[5, 4.3], [0, 2]]});
  const d = spaceDelta(spaceField(flat(p, 0)), spaceField(flat(p, 2)));
  assert.ok(d.gained > 3, `gained ${d.gained}`);
});
test('contours: iso-line of a field exists between the two teams and every vertex lies inside the grid', () => {
  const p = synth({O1: [0, 7.5], O2: [5.5, 4], X1: [0, 6.5], X2: [-2, 3]});
  const f = spaceField(flat(p, 1));
  const c = contours(f, 0);
  assert.ok(c.length > 20, `${c.length} segments`);
  for (const [a, b] of c) for (const q of [a, b]) assert.ok(q[0] >= -7.5 && q[0] <= 7.5 && q[1] >= 0 && q[1] <= 10.5);
});
test('space field is deterministic (same play, same t -> identical bytes)', () => {
  const p = load('horns-rp-a-help');
  const a = spaceField(viState(p, 6.75)), b = spaceField(viState(p, 6.75));
  assert.deepEqual(Array.from(a.m), Array.from(b.m));
});
test('space field is temporally smooth on a real play (no cell jumps > 0.6 s between 30 Hz frames)', () => {
  const p = load('horns-rp-a-help');
  let worst = 0;
  for (let t = 5.0; t < 8.5; t += 1 / 30) {
    const a = spaceField(flat(p, t), 0.5), b = spaceField(flat(p, t + 1 / 30), 0.5);
    for (let i = 0; i < a.m.length; i++) worst = Math.max(worst, Math.abs(a.m[i] - b.m[i]));
  }
  assert.ok(worst < 0.6, `worst per-frame change ${worst.toFixed(3)} s`);
});

// ---------------------------------------------------------------- superiority
test('superiority: 2 attackers vs 1 engaged defender on the ball side = 2v1; with a second defender = none', () => {
  const p = synth({O1: [3, 7], O2: [5.5, 3.5], X1: [2.6, 6.2], X2: [-3, 3]});
  const s = superiority(flat(p, 1));
  assert.equal(s?.label, '2v1');
  assert.deepEqual(s?.att, ['O1', 'O2']);
  const q = synth({O1: [3, 7], O2: [5.5, 3.5], X1: [2.6, 6.2], X2: [5.0, 3.0]});
  assert.equal(superiority(flat(q, 1)), null);
});
test('superiority: a defender BEHIND the play (farther from the rim than the attacker) does not count', () => {
  const p = synth({O1: [3, 6], O2: [5.5, 3.5], X1: [3.2, 8.2], X2: [-3, 3]});
  assert.equal(superiority(flat(p, 1))?.label, '2v0');
});
test('superiority on a real play: horns-rp-a-help reads 2v1 at the roll/pop decision (play: X4 must choose)', () => {
  const p = load('horns-rp-a-help');
  const tl = vis3Timeline(p);
  const at = tl.tracks.sup[Math.round(p.marks.decision * tl.hz)];
  assert.equal(at, '2v1');
});

// ---------------------------------------------------------------- mismatch
test('mismatch: no bodies metadata -> never a tag (not guessed from names)', () => {
  const p = synth({O1: [0, 7], X1: [0, 6.3]});
  assert.equal(mismatches(p, flat(p, 1)).length, 0);
});
test('mismatch: veer2-switch after the switch = X1 SIZE (+23 cm on O5), X5 SPEED on O1; none before the switch', () => {
  const p = load('veer2-switch');
  assert.equal(assignedAt(p, 'X1', 2.2), 'O5');
  const before = mismatches(p, viState(p, 1.0));
  assert.equal(before.length, 0);
  const tl = vis3Timeline(p);
  const i = Math.round(2.6 * tl.hz);
  assert.equal(tl.tracks['mm:X1'][i], 'size');
  assert.equal(tl.tracks['mm:X5'][i], 'speed');
  const m = mismatches(p, viState(p, 2.6)).find((x) => x.defender === 'X1');
  assert.equal(m?.dh, 0.23);
});

// ---------------------------------------------------------------- gauge
test('gauge: display track never changes by less than one step and has no back-and-forth flicker', () => {
  const p = load('veer2-switch');
  const g = gaugeTrack(p, 'O1', 'X5');
  let flips = 0;
  for (let i = 2; i < g.length; i++) if (g[i] !== g[i - 1] && g[i] === g[i - 2] && g[i - 1] !== g[i - 2]) flips++;
  assert.equal(flips, 0);
  for (let i = 1; i < g.length; i++) if (g[i] !== g[i - 1]) assert.ok(Math.abs(g[i] - g[i - 1]) >= 0.099);
  const raw = Math.hypot(viState(p, 3).pos.O1[0] - viState(p, 3).pos.X5[0], viState(p, 3).pos.O1[1] - viState(p, 3).pos.X5[1]);
  assert.ok(Math.abs(g[90] - raw) <= 0.17, `shown ${g[90]} raw ${raw}`);
});

// ---------------------------------------------------------------- screen wedge
test('screen wedge: chicago-b pin-down O4 > O2, screener in the defender\'s line (IN THE WAY), phases dashed -> solid', () => {
  const p = load('chicago-b-backdoor');
  const sc = screensOf(p)[0];
  const w = screenWedge(p, sc);
  assert.equal(sc.screener, 'O4');
  assert.ok(w.inWay, `block gap ${w.blockGap}`);
  assert.ok(w.angle >= 0 && w.angle <= 180);
  assert.equal(wedgePhase(sc, sc.tSet - 0.3), 'potential');
  assert.equal(wedgePhase(sc, sc.tSet + 0.1), 'real');
  assert.equal(wedgePhase(sc, sc.tSet - 2), null);
});

// ---------------------------------------------------------------- cones
test('influence cones: orientation-only basis, radius grows with speed along the heading and is capped', () => {
  const p = synth({O1: [0, 7], X1: [[0, 5], [0, 5]], X2: [[-3, 3], [3, 3]]});
  const c = influenceCones(viState(p, 1, (_p, id) => (id === 'X2' ? 0 : Math.PI)));
  const x1 = c.find((q) => q.defender === 'X1')!, x2 = c.find((q) => q.defender === 'X2')!;
  assert.ok(x2.r > x1.r, `${x2.r} > ${x1.r}`);
  assert.ok(x2.r <= 3.2);
  assert.match(x1.basis, /not gaze/);
});

// ---------------------------------------------------------------- cuts + space created
test('cuts: chicago-b backdoor cut by O2 is detected; the cut opens offence space (delta of the map)', () => {
  const p = load('chicago-b-backdoor');
  const cut = cutsOf(p).find((c) => c.cutter === 'O2');
  assert.ok(cut, JSON.stringify(cutsOf(p)));
  assert.ok(cut!.t0 >= 2.2 && cut!.t0 <= 2.8, `cut start ${cut!.t0} (play mark cut = 2.4)`);
  const cs = cutSpace(p, cut!, cut!.t1);
  assert.ok(cs.gained > 2, `gained ${cs.gained}`);
  assert.ok(cs.created + cs.lane > 0);
});
test('cuts: a standing attacker never produces a cut', () => {
  assert.equal(cutsOf(synth({O1: [0, 7], O2: [5, 3], X1: [0, 6]})).length, 0);
});

// ---------------------------------------------------------------- positioning errors
test('help late: chicago-v3-trail-drive flags ONLY X4 (play note: "late help contest"), not a sequence of defenders', () => {
  const p = load('chicago-v3-trail-drive');
  const tl = vis3Timeline(p);
  const flagged = Object.keys(tl.tracks).filter((k) => k.startsWith('err:') && tl.tracks[k].some((v) => v === 'help-late'));
  assert.deepEqual(flagged, ['err:X4']);
});
test('too deep: a sagging defender whose perimeter man cannot be contested in time is flagged; a close one is not', () => {
  const deep = synth({O1: [4, 7], O2: [6.6, 1.3], X1: [3.6, 6.3], X2: [-0.9, 3.0]});
  const e = positioningErrors(deep, flat(deep, 1), [], new Set());
  assert.equal(positioningErrors(deep, flat(deep, 1)).length, 0, 'same spot is the HELP role by design -> not red');
  assert.equal(e.length, 1);
  assert.equal(e[0].defender, 'X2');
  assert.equal(e[0].rule, 'too-deep');
  const ok = synth({O1: [4, 7], O2: [6.6, 1.3], X1: [3.6, 6.3], X2: [5.6, 2.0]});
  assert.equal(positioningErrors(ok, flat(ok, 1), [], new Set()).length, 0);
});
test('too deep is NOT flagged for a defender in a rotation role by design (lab-lm-wrong low man)', () => {
  const p = load('lab-lm-wrong');
  const tl = vis3Timeline(p);
  assert.ok(!Object.keys(tl.tracks).some((k) => k === 'err:X4' && tl.tracks[k].some((v) => v)), 'X4 low man not red');
});
test('drives: chicago-v3 drive by O2 found', () => {
  assert.ok(drivesOf(load('chicago-v3-trail-drive')).some((d) => d.holder === 'O2'));
});

// ---------------------------------------------------------------- post-screen window
test('advantage window: chicago-b pin-down creates a window for O2 (gap >= 2 m) that closes; synthetic tight screen creates none', () => {
  const p = load('chicago-b-backdoor');
  const w = advantageWindow(p, screensOf(p)[0]);
  assert.ok(w && w.peak >= 2 && w.dur > 0.2 && w.t1 > w.t0, JSON.stringify(w && {t0: w.t0, t1: w.t1, peak: w.peak}));
  const q = synth({O1: [0, 7], O2: [[4, 4], [5, 4]], X2: [[4.3, 4.6], [5.3, 4.6]], O4: [3.9, 4.8]});
  const fake = {kind: 'off-ball' as const, screener: 'O4', user: 'O2', userDef: 'X2', tSet: 0.2, tEnd: 1, tGo: 0.3, spot: [3.9, 4.8] as [number, number]};
  assert.equal(advantageWindow(q, fake), null);
});

// ---------------------------------------------------------------- stability on real plays
test('flicker: every vis3 categorical track has no state shorter than 3 ticks (0.2 s at 15 Hz) and < 1.2 changes/s', () => {
  for (const id of ['horns-rp-a-help', 'chicago-b-backdoor', 'veer2-switch', 'chicago-v3-trail-drive', 'lab-lm-wrong']) {
    const p = load(id);
    const tl = vis3Timeline(p);
    for (const [k, tr] of Object.entries(tl.tracks)) {
      let run = 1;
      for (let i = 1; i < tr.length; i++) {
        if (tr[i] === tr[i - 1]) { run++; continue; }
        if (i - run > 0) assert.ok(run >= 3, `${id} ${k} state ${tr[i - 1]} lasted ${run} ticks`);
        run = 1;
      }
      assert.ok(changes(tr) / p.duration < 1.2, `${id} ${k} ${changes(tr)} changes`);
    }
  }
});
test('determinism: the timeline of a fresh copy of the play is identical (no hidden state)', () => {
  const a = vis3Timeline(load('chicago-b-backdoor')), b = vis3Timeline(load('chicago-b-backdoor'));
  assert.deepEqual(a.tracks, b.tracks);
  assert.deepEqual(a.windows.map((w) => [w.t0, w.t1, w.peak]), b.windows.map((w) => [w.t0, w.t1, w.peak]));
});

console.log(`\n${n} tests passed`);
