// node --experimental-strip-types --no-warnings --test src/gev2/vfx/vfx.test.ts        (from template/)
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {fileURLToPath} from 'node:url';
import type {Anim} from '../anim';
import type {Intel} from '../intel';
import {effect, EFFECTS, effectFor, optionName, optionsOf, rotationLinks} from './catalogue.ts';
import {choose, countAt, direct, holders, keysOf, lessonOf, LESSONS} from './director.ts';
import {acrossOf, arm, contest, cut, groundAt, hull, lengthOf, markOf, pairs, passWindow, timeFor, toLine} from './geom.ts';
import type {V2} from './geom.ts';
import type {Kind} from './lines.ts';
import {figureAt, freeSide, LIMIT, LINES, lintLines, NOW, profileOf, PROFILES, twoMen, whereOf} from './lines.ts';
import {placeLabel, quietSpot, SAFE, wordSpots} from './place.ts';
import {clipAt, freezeMap, playAt, RAMP, spread} from './time.ts';

const here = path.dirname(fileURLToPath(import.meta.url)), plays = path.resolve(here, '../../../tactical/plays');
const IDS = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation'];
const load = (id: string) => ({play: JSON.parse(fs.readFileSync(`${plays}/${id}.json`, 'utf8')), intel: JSON.parse(fs.readFileSync(`${plays}/${id}.intel.json`, 'utf8')) as Intel});
const at = (play: any, id: string, t: number): V2 => { const k = play.tracks[id] as number[][]; let i = 0; while (i < k.length - 2 && k[i + 1][0] <= t) i++; const u = Math.max(0, Math.min(1, (t - k[i][0]) / Math.max(1e-9, k[i + 1][0] - k[i][0]))); return [k[i][1] + (k[i + 1][1] - k[i][1]) * u, k[i][2] + (k[i + 1][2] - k[i][2]) * u]; };
const vel = (play: any, id: string, t: number): V2 => { const a = at(play, id, t - 0.02), b = at(play, id, t + 0.02); return [(b[0] - a[0]) / 0.04, (b[1] - a[1]) / 0.04]; };

test('catalogue: at least 20 effects, complete data, painters and effects exist', () => {
  assert.ok(EFFECTS.length >= 20, `${EFFECTS.length} effects`);
  assert.equal(new Set(EFFECTS.map((e) => e.name)).size, EFFECTS.length);
  const src = ['painters.ts', 'air.ts'].map((f) => fs.readFileSync(path.join(here, f), 'utf8')).join('\n'), P = new Set([...src.matchAll(/registerPainter\('(\w+)'/g)].map((m) => m[1])), X = new Set([...src.matchAll(/registerFx\('(\w+)'/g)].map((m) => m[1]));
  for (const id of IDS) {
    const {play, intel} = load(id);
    for (const e of intel.events) {
      const E = effectFor(e);
      if (!E) continue;
      const q = E.build(e, {clip: [0, 2], play, intel, frozen: true});
      assert.ok((q.floor?.length ?? 0) + (q.fx?.length ?? 0) > 0, `${id} ${e.id}: nothing drawn`);
      for (const f of q.floor ?? []) assert.ok(P.has(f.painter), `painter ${f.painter}`);
      for (const f of q.fx ?? []) assert.ok(X.has(f.fx), `fx ${f.fx}`);
      for (const l of q.labels ?? []) assert.ok(l.text.length <= 16 && l.text === l.text.toUpperCase(), `word "${l.text}"`);
    }
  }
  for (const e of EFFECTS) assert.ok(e.purpose && e.when && e.params && e.min >= 0.3 && typeof e.build === 'function', e.name);
  assert.throws(() => effect('nope'), /no effect/);
});

test('book: every effect finds a real moment in one of the five plays, all numbers finite', () => {
  const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'gev2-vfx-')), 'book.json');
  const r = JSON.parse(execFileSync(process.execPath, ['--experimental-strip-types', '--no-warnings', 'scripts/gev2-vfx.mts', 'book', f], {cwd: path.resolve(here, '../../..'), encoding: 'utf8'}));
  assert.deepEqual(r.missing, []);
  assert.deepEqual([...r.names].sort(), EFFECTS.map((e) => e.name).sort());
  const B = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const s of B.shots) for (const l of [s.floor, s.fx, s.labels, s.calm]) for (const i of l) JSON.stringify(i, (k, v) => { assert.ok(v !== null, `${JSON.stringify(i)}: ${k}`); return v; });
  assert.equal(B.shots.reduce((n: number, s: any) => n + s.duration, 0), EFFECTS.length * 4);
});

test('director: rules hold on five plays and every lesson', () => {
  let cases = 0;
  for (const id of IDS) for (const lesson of [undefined, ...Object.keys(LESSONS)]) for (const max of [1, 2]) {
    const {play, intel} = load(id), before = JSON.stringify([play, intel]), d = direct(play, intel, {lesson, max}), tag = `${id} ${lesson} max ${max}`;
    cases++;
    assert.equal(JSON.stringify([play, intel]), before, `${tag}: input changed`);
    assert.deepEqual(direct(play, intel, {lesson, max}), d, `${tag}: not deterministic`);
    assert.ok(d.beats.some((b) => b.event), `${tag}: no idea chosen`);
    JSON.stringify(d, (k, v) => { if (typeof v === 'number') assert.ok(Number.isFinite(v), `${tag}: ${k} = ${v}`); return v; });
    // time: from start to end, never backwards
    for (let i = 1; i < d.time.length; i++) assert.ok(d.time[i][0] > d.time[i - 1][0] && d.time[i][1] >= d.time[i - 1][1], `${tag}: time map`);
    assert.ok(Math.abs(d.time[d.time.length - 1][0] - d.duration) < 0.002);
    // one idea at a time, in order
    const S = d.beats;
    S.forEach((b, i) => { assert.ok(b.clip[1] > b.clip[0] && b.clip[1] <= d.duration + 1e-6, `${tag}: ${b.id}`); if (i) assert.ok(b.clip[0] >= S[i - 1].clip[1] - 1e-6, `${tag}: ${b.id} overlaps ${S[i - 1].id}`); });
    for (let c = 0; c < d.duration; c += 1 / 30) assert.ok(countAt(d, c) <= max, `${tag}: ${countAt(d, c)} overlays at ${c.toFixed(2)}`);
    // words: 0.9 s fully readable
    for (const l of d.labels) assert.ok(l.clip![1] - l.clip![0] - (l.in ?? 0.3) - (l.out ?? 0.24) >= 0.899 || (l as any).beat.includes('decision'), `${tag}: "${l.text}" ${JSON.stringify(l.clip)}`);
    // the ring of the man with the ball does not blink
    const R = d.floor.filter((f) => f.painter === 'playerRing').sort((a, b) => a.clip![0] - b.clip![0]);
    R.forEach((r, i) => { if (i && R[i - 1].args.id === r.args.id) assert.ok(r.clip![0] - R[i - 1].clip![1] > 0.3, `${tag}: ring of ${r.args.id} blinks at ${r.clip![0]}`); assert.ok(r.clip![1] - r.clip![0] > 0.45, `${tag}: ring for ${(r.clip![1] - r.clip![0]).toFixed(2)} s`); });
    // the camera is told who has to be in the picture: real players, the ball holder among them
    for (const b of S) { assert.ok(b.see.players.every((p) => play.tracks[p]), `${tag}: ${b.id} sees ${b.see.players}`); const h = holders(play).find((q) => q.from <= b.t[0] && q.to > b.t[0]); assert.ok(!h || b.see.players.includes(h.player), `${tag}: ${b.id} without the ball`); }
    for (const b of S.filter((q) => q.event)) {
      const e = intel.events.find((q) => q.id === b.event)!, a = playAt(d.time, b.clip[0]), z = playAt(d.time, b.clip[1]);
      assert.ok(a >= e.t0 - 0.01, `${tag}: ${b.id} shown ${(e.t0 - a).toFixed(2)} s before it is true`);
      assert.ok(z <= Math.max(e.t1 + 0.35, a + 0.4) + 0.02, `${tag}: ${b.id} lives ${(z - e.t1).toFixed(2)} s after it ended`);
      for (const p of b.players) assert.ok(play.tracks[p], `${tag}: ${p}`);
      // the players of the idea keep their light, nobody else is named
      const C = d.calm.find((q) => q.beat === b.id)!;
      assert.ok(C && C.players!.length <= 6 && (C.players!.length || C.at!.length), `${tag}: ${b.id} leaves nothing lit`);
      if (b.kind === 'decision') { const m = (b.clip[0] + b.clip[1]) / 2; assert.ok(Math.abs(playAt(d.time, m + 0.3) - playAt(d.time, m - 0.3)) < 1e-3, `${tag}: decision not frozen`); }
    }
  }
  assert.equal(cases, 80);
});

test('director: chooses the story of the play, and takes one by hand', () => {
  const kinds = (id: string, o = {}) => { const {play, intel} = load(id); return direct(play, intel, o).beats.filter((b) => b.event).map((b) => b.kind); };
  // no lesson: what set him free, the first advantage, the decision; lesson: what it teaches
  assert.deepEqual(kinds('gev2-spain'), ['screen_impact', 'advantage', 'decision']);
  assert.deepEqual(kinds('gev2-spain', {lesson: 'spain'}), ['screen_impact', 'screen_impact', 'decision']);
  assert.deepEqual(kinds('gev2-spain', {lesson: 'auto'}), kinds('gev2-spain', {lesson: 'spain'}));
  assert.ok(kinds('gev2-iso').includes('advantage'));
  assert.ok(kinds('gev2-zone23').includes('superiority'));
  assert.deepEqual(kinds('gev2-spain', {beats: ['help_commit', 'screen_impact-1']}), ['screen_impact', 'help_commit']);
  const {play, intel} = load('gev2-spain');
  assert.throws(() => direct(play, intel, {beats: ['nothing']}), /no event/);
  assert.equal(lessonOf('Overload the 2-3 zone'), 'zone');
  assert.equal(lessonOf('something else'), null);
  assert.ok(keysOf(play).LOB > 3);
  assert.equal(choose(intel, {lesson: null, ideas: 1, from: 0, to: 9}).length, 1);
  assert.equal(direct(play, intel, {words: false}).labels.length, 0);
});

test('decision: two or three real options, the chosen one is the one the play takes', () => {
  for (const id of IDS) {
    const {play, intel} = load(id);
    for (const e of intel.events.filter((q) => q.type === 'decision')) {
      const {options, taken} = optionsOf(e, (p) => at(play, p, e.t0));
      assert.ok(options.length >= 1 && options.length <= 3, `${id} ${e.id}`);
      const t = e.geometry.taken as string, o = options[taken];
      assert.equal(t.startsWith('pass ') ? `pass ${o.to}` : o.kind, t, `${id} ${e.id}`);
      assert.equal(new Set(options.map((q) => q.to)).size, options.length, 'two options on one place');
    }
  }
  assert.equal(optionName('pass', [0.4, 4.5], 'overhead pass clear by 0.6 m'), 'LOB');
  assert.equal(optionName('pass', [6.85, 1.35]), 'CORNER');
  assert.equal(optionName('pass', [-5.1, 6.9]), 'WING');
  assert.equal(optionName('shot', null), 'SHOT');
});

test('passing window: the corridor is the clearance the intelligence measured', (tt) => {
  let n = 0, worst = 0;
  for (const id of IDS) {
    const {play, intel} = load(id), X = Object.keys(play.tracks).filter((k) => k.startsWith('X'));
    for (const e of intel.events.filter((q) => q.type === 'passing_window')) {
      // smallest clearance over the interval with the path (style, side step) that was chosen
      let m = 9;
      for (let t = e.t0; t <= e.t1 + 1e-6; t += 0.04) {
        const a = at(play, e.players[0], t), b = at(play, e.players[1], t), L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, def = X.map((d) => ({id: d, p: at(play, d, t), v: vel(play, d, t)}));
        let best = -9;
        for (const off of [0, 0.45, -0.45]) for (const st of ['chest', 'overhead']) { if (st === 'overhead' && L <= 3.2) continue; best = Math.max(best, passWindow([a[0] - ((b[1] - a[1]) / L) * off, a[1] + ((b[0] - a[0]) / L) * off], b, st, def, 12).min); }
        m = Math.min(m, best);
      }
      n++;
      worst = Math.max(worst, Math.abs(m - e.geometry.clearance_m));
    }
  }
  tt.diagnostic(`${n} windows, worst difference ${worst.toFixed(3)} m`);
  assert.ok(n > 25 && worst < 0.12, `${n} windows, worst difference ${worst.toFixed(3)} m`);
});

test('numbers on the floor: seconds of the open shooter and metres of the closeout are those of the intelligence', (tt) => {
  let n = 0, ds = 0, dm = 0;
  for (const id of IDS) {
    const {play, intel} = load(id), X = Object.keys(play.tracks).filter((k) => k.startsWith('X'));
    for (const e of intel.events.filter((q) => q.type === 'open_shooter' || q.type === 'contested_catch')) {
      const q = contest(at(play, e.players[0], e.t0), X.map((d) => ({id: d, p: at(play, d, e.t0), v: vel(play, d, e.t0)})));
      n++;
      // the only thing the live measure does not see is a screen in the way: the item carries it
      const plus = effectFor(e)!.build(e, {clip: [0, 2], play, intel}).floor![0].args.plus as number;
      assert.ok(plus === 0 || Math.abs(plus - 0.45) < 0.25, `${id} ${e.id}: plus ${plus}`);
      ds = Math.max(ds, Math.abs(q.s + plus - e.geometry.arrival_s));
      dm = Math.max(dm, Math.abs(Math.hypot(...(at(play, e.players[0], e.t0).map((v, i) => v - at(play, e.players[1], e.t0)[i]) as V2)) - e.geometry.distance_m));
    }
  }
  tt.diagnostic(`${n} catches, worst difference ${ds.toFixed(3)} s, ${dm.toFixed(3)} m`);
  assert.ok(n >= 6 && ds < 0.05 && dm < 0.03, `${n} catches, ${ds.toFixed(3)} s, ${dm.toFixed(3)} m`);
});

test('measures: reach, time, free man, lines', () => {
  assert.equal(arm(1.5), 0.75);
  assert.equal(arm(3), 0);
  assert.equal(timeFor(0), 0);
  assert.ok(Math.abs(timeFor(3) - 1) < 0.02);
  assert.ok(contest([0, 5], [{id: 'X1', p: [0, 3], v: [0, 0]}]).s > 0.5);
  assert.deepEqual(pairs([{id: 'O1', p: [0, 5]}, {id: 'O2', p: [5, 5]}], [{id: 'X1', p: [1, 4]}]).free, ['O2']);
  assert.ok(Math.abs(toLine([1, 1], [0, 0], [2, 0]).d - 1) < 1e-9);
  assert.equal(hull([[0, 0], [2, 0], [2, 2], [0, 2], [1, 1]]).length, 4);
  assert.ok(Math.abs(lengthOf(cut([[0, 0], [4, 0], [4, 4]], 1, 6)) - 5) < 1e-9);
  assert.deepEqual([markOf({'roll.start': 2, 'X-OUT': 3}, 'roll.start+0.25'), markOf({'X-OUT': 3}, 'X-OUT'), markOf({'X-OUT': 3}, 'X-OUT-1'), markOf(undefined, 4)], [2.25, 3, 2, 4]);
  assert.throws(() => markOf({}, 'nothing'), /not in the play/);
  const {intel} = load('gev2-rotation'), L = rotationLinks(intel);
  assert.ok(L.length >= 2 && L.every((l, i) => !i || l.from >= L[i - 1].from), 'in the order they leave');
});

const synth = (): Anim => {
  const n = 121, fps = 60, hips = new Float32Array(n * 3), feet = new Float32Array(n * 8);
  for (let i = 0; i < n; i++) { const t = i / fps, x = 3 * t; hips.set([x + 0.03 * Math.sin(t * 40), 5, 1], i * 3); const l = Math.sin(t * 9) > 0; feet.set(l ? [x, 5.1, 0, 1, 0, 0, 0, 0] : [0, 0, 0, 0, x, 4.9, 0, 1], i * 8); }
  return {play: 's', engine: 's', fps, n, duration: 2, bones: [], players: {O1: {id: 'O1', team: 'O', rig: '', sc: 1, q: new Int16Array(0), hips, feet, morphNames: [], morph: new Float32Array(0), cloth: new Float32Array(0)}}, ball: {pos: new Float32Array(n * 3), holder: [], flight: []}} as Anim;
};
test('ring anchor: under the body, no jitter, ignores a foot in the air', () => {
  const a = synth();
  let jr = 0, jf = 0, far = 0;
  for (let i = 2; i < 119; i++) {
    const t = i / 60, p = groundAt(a, 'O1', t), h = a.players.O1.hips, f = (k: number) => groundAt(a, 'O1', t + k / 60)[0];
    if (t > 0.35 && t < 1.65) far = Math.max(far, Math.hypot(p[0] - 3 * t, p[1] - 5));
    jr += (h[(i + 1) * 3] - 2 * h[i * 3] + h[(i - 1) * 3]) ** 2;
    jf += (f(1) - 2 * f(0) + f(-1)) ** 2;
  }
  assert.ok(far < 0.03, `anchor ${far.toFixed(3)} m off the body`);
  assert.ok(jf < jr * 0.02, `jitter ${(jf / jr).toFixed(3)} of the raw hips`);
});

test('words: never over a face or the ball, inside the safe area', () => {
  const face = (x: number, y: number) => ({x, y, r: 34});
  const free = placeLabel([{x: 540, y: 800, fx: 540, fy: 1100, avoid: [face(540, 850)]}], 200, 70);
  assert.deepEqual([free.dx, free.hits, free.out, free.at], [0, 0, 0, 'head']);
  // another face right above him: the word moves away
  const busy = placeLabel([{x: 540, y: 800, fx: 540, fy: 1100, avoid: [face(540, 850), face(540, 730)]}], 200, 70);
  assert.equal(busy.hits, 0);
  assert.ok(Math.hypot(busy.dx - free.dx, busy.dy - free.dy) > 20);
  const edge = placeLabel([{x: 60, y: 800, fx: 60, fy: 1100, avoid: []}], 220, 70);
  assert.ok(60 + edge.dx - 110 >= SAFE.x0 - 1, `dx ${edge.dx}`);
  // two words at the same time do not lie on each other
  // somebody else's body above the head: the word steps aside, but rather over a shirt than over a face
  const body = {x: 540, y: 720, r: 60}, aside = placeLabel([{x: 540, y: 800, fx: 540, fy: 1100, avoid: [], soft: [body]}], 200, 70), all = [-3, -2, -1, 0, 1, 2, 3].flatMap((i) => [-1, 0, 1, 2, 3, 4, 5].map((j) => ({x: 540 + i * 110, y: 560 + j * 110, r: 80})));
  assert.ok(Math.abs(aside.dx) > 60 || aside.dy < -120, `word over a body: ${JSON.stringify(aside)}`);
  assert.equal(placeLabel([{x: 540, y: 800, fx: 540, fy: 1100, avoid: [face(540, 850)], soft: all}], 200, 70).hits, 0);
  const two = placeLabel([{x: 540, y: 800, fx: 540, fy: 1100, avoid: [], taken: [[400, 690, 680, 780]]}], 200, 70);
  const y = 800 + two.dy, x = 540 + two.dx;
  assert.ok(two.at === 'feet' || x + 100 < 400 || x - 100 > 680 || y + 35 < 690 || y - 35 > 780);
});

test('floor: number and words find a free place: no node, no other word, no body under them', () => {
  // four causes two metres apart (the old chain wrote every word to the right of its number, over the next number)
  const N: V2[] = [[-1.4, 3.7], [-0.5, 2.4], [1.3, 2.6], [3.2, 2.9]], W = ['BEATEN', 'HELP', 'ROTATE', 'OPEN'];
  for (const yaw of [0, 60, -75]) {
    const r = (yaw * Math.PI) / 180, dn: V2 = [-Math.sin(r), Math.cos(r)], rt: V2 = [-dn[1], dn[0]], S = wordSpots(N, W, 0.4, rt, dn).map((q) => q!), U = N.map((p): V2 => [p[0] * rt[0] + p[1] * rt[1], p[0] * dn[0] + p[1] * dn[1]]);
    S.forEach((a, i) => {
      S.slice(i + 1).forEach((b) => assert.ok(a.box[2] <= b.box[0] + 1e-6 || b.box[2] <= a.box[0] + 1e-6 || a.box[3] <= b.box[1] + 1e-6 || b.box[3] <= a.box[1] + 1e-6, `yaw ${yaw}: words overlap`));
      U.forEach((q, j) => assert.ok(q[0] + 0.3 <= a.box[0] || q[0] - 0.3 >= a.box[2] || q[1] + 0.3 <= a.box[1] || q[1] - 0.3 >= a.box[3], `yaw ${yaw}: ${W[i]} lies on number ${j + 1}`));
      assert.ok(Math.hypot((a.box[0] + a.box[2]) / 2 - U[i][0], (a.box[1] + a.box[3]) / 2 - U[i][1]) < 2.1, 'word beside its own number');
    });
  }
  // a camera so near that the last step stands at the edge of the picture: its word turns inwards, no letter is lost
  const across = acrossOf([0, 11, 5], [0, 2.6, 1], 34);
  assert.ok(across([-1, 2.6]) > 0.2 && across([1, 2.6]) < -0.2 && Math.abs(across([0, 2.6])) < 1e-9, 'x < 0 is on the right, seen from half court');
  for (const edge of [-1, 1]) {
    const S = wordSpots([[0, 3.2], [edge * 1.45, 2.6]], ['HELP', 'ROTATE'], 0.3, [-1, 0], [0, 1], 0.36, [], across).map((q) => q!), at = (q: number, y: number) => Math.abs(across([-q, y]));
    for (const w of S) assert.ok(at(w.box[0], (w.box[1] + w.box[3]) / 2) < 0.97 && at(w.box[2], (w.box[1] + w.box[3]) / 2) < 0.97, `word leaves the picture at ${edge}`);
    const wild = wordSpots([[0, 3.2], [edge * 1.45, 2.6]], ['HELP', 'ROTATE'], 0.3, [-1, 0], [0, 1], 0.36, [])[1]!;
    if (edge < 0) assert.ok(at(wild.box[2], 2.6) > 0.97, 'the case is a real one');
  }
  const B: V2[] = [[4.7, 4.8], [5.75, 5.6], [5.8, 1.8], [6.85, 1.35]], line: V2[][] = [[[-0.5, 2.4], [4.7, 4.8]]], q = quietSpot(B[0], 0.4, B, line);
  assert.ok(Math.min(...B.map((b) => Math.hypot(b[0] - q[0], b[1] - q[1]))) > 0.75, 'number on a body');
  assert.ok(Math.hypot(q[0] - B[0][0], q[1] - B[0][1]) < 1.45 && Math.abs(q[0]) < 7.3, 'number too far away');
  assert.deepEqual(quietSpot(B[0], 0.4, B, line), q);
});

test('time: freeze holds, slow-down before, ramp back; same curve as World.ts', () => {
  const K = freezeMap(1, 5, [{at: 3, hold: 2}]), a = clipAt(K, 2.999);
  assert.ok(Math.abs(playAt(K, a + 0.2) - 3) < 0.002 && Math.abs(playAt(K, a + 1.8) - 3) < 0.002);
  assert.equal(playAt(K, 99), 5);
  for (let c = 0; c < 6; c += 0.01) assert.ok(playAt(K, c + 0.01) >= playAt(K, c) - 1e-9);
  const body = (s: string, n: string) => { const m = s.match(new RegExp(`export const ${n} = [^\\n]*\\n([\\s\\S]*?)\\n};`)); assert.ok(m, n); return m![1].replace(/\s+/g, ''); };
  assert.equal(body(fs.readFileSync(path.join(here, 'time.ts'), 'utf8'), 'playAt'), body(fs.readFileSync(path.join(here, '../World.ts'), 'utf8'), 'timeAt'));
});

// ---------------------------------------------------------------- V2.1: the line code
const code = (f: string) => fs.readFileSync(path.join(here, f), 'utf8').split('\n').filter((l) => !/^\s*(\/\/|\/?\*)/.test(l)).join('\n');
test('line code: a pass is the only dashed line, a run is whole, a future is hollow', () => {
  for (const k of Object.keys(LINES) as Kind[]) assert.equal(!!LINES[k].dash, k === 'pass', `${k} dash`);
  assert.ok(LINES.future.w < LINES.run.w / 2 && LINES.future.glow === 0, 'a future is a faint outline');
  assert.ok(LINES.distance.w < LINES.run.w / 2 && LINES.distance.end === 'caps' && LINES.run.end === 'arrow');
  // no painter types a dash of its own: it comes from the table or from the data (which lintLines checks)
  assert.deepEqual([...code('painters.ts').matchAll(/dash: *\[[^\]]*\]/g)].map((m) => m[0]), []);
  assert.ok(/LINES\.pass/.test(code('air.ts')) && !/dash: *\[/.test(code('air.ts')));
});
test('distance: the figure stands on its rule or beside it, never behind the body that is nearer to the camera', () => {
  const rt: V2 = [1, 0], dn: V2 = [0, 1];
  for (let L = 0.6; L < 9; L += 0.3) for (let w = 0; w < 6.28; w += 0.2) {
    const a: V2 = [0, 0], b: V2 = [L * Math.cos(w), L * Math.sin(w)], q = figureAt(a, b, 0.53, 0.25, rt, dn);
    assert.ok(q.off <= LIMIT.figure, `${L.toFixed(1)} m, ${w.toFixed(1)}: ${q.off}`);
    if (q.inside) assert.ok(toLine(q.at, a, b).d < 1e-6 && Math.min(Math.hypot(...q.at), Math.hypot(q.at[0] - b[0], q.at[1] - b[1])) > LIMIT.ring + q.gap - 1e-6, 'on the rule, clear of both rings');
    else { const near = b[1] > 0 ? b : a, m: V2 = [b[0] / 2, b[1] / 2]; if (Math.abs(b[0]) > 0.4 && Math.abs(b[1]) > 0.4) assert.ok((q.at[0] - m[0]) * (near[0] - m[0]) < 0 || q.at[1] > Math.max(a[1], b[1]), `behind the nearer body at ${w.toFixed(1)}`); }
  }
  assert.equal(freeSide([0, 0], [2, 2], rt, dn), -1);
  assert.equal(freeSide([0, 0], [-2, 2], rt, dn), 1);
});
test('light: ideas that follow each other hand over, no ramp under half a second, at most 35 % darker, skin is left alone', () => {
  const S = [{a: 1, b: 3, in: 0.14, out: 0.14}, {a: 3.1, b: 5}, {a: 5.2, b: 7}], sum = (t: number) => spread(S, t, 0).reduce((x, y) => x + y, 0);
  for (let t = 1.5; t < 6.5; t += 0.02) assert.ok(sum(t) > 0.985 && sum(t) < 1.015, `the light comes back at ${t.toFixed(2)}: ${sum(t).toFixed(2)}`);
  for (let t = 0.9; t < 7.2; t += 1 / 30) assert.ok(Math.abs(sum(t + 1 / 30) - sum(t)) < (1.5 / RAMP) * (1 / 30) + 1e-6, `pumps at ${t.toFixed(2)}`);
  assert.ok(sum(0.99) === 0 && sum(7.01) === 0 && RAMP >= LIMIT.ramp);
  // two ideas far apart: the light may come back between them
  assert.ok(spread([{a: 0, b: 2}, {a: 4, b: 6}], 3, 0).every((x) => x === 0));
  const src = fs.readFileSync(path.join(here, 'calm.ts'), 'utf8'), look = src.match(/look: \{value: new THREE\.Vector2\(([\d.]+), ([\d.]+)\)/)!, body = new RegExp(src.match(/const BODY = \/(.*)\/i;/)![1], 'i');
  assert.ok(Number(look[1]) <= LIMIT.calm && Number(look[2]) <= 0.15, `${look[1]} ${look[2]}`);
  for (const k of ['skin', 'skin|2', 'eyes', 'hair', 'other|hair', 'brows']) assert.ok(body.test(k), k);
  for (const k of ['court', 'kit', 'jersey', 'ball', 'shoe', 'arena', 'other|shoe']) assert.ok(!body.test(k), k);
});
test('profiles: social has less and bigger, tactical has more and finer; the engine starts with one of them', () => {
  const {social: s, tactical: t} = PROFILES;
  assert.ok(s.px > t.px && s.max < t.max && s.weight > t.weight && t.px >= LIMIT.px);
  assert.equal(profileOf({style: 'signatureV2'} as any), 'social');
  assert.equal(profileOf({style: 'tacticalPro'} as any), 'tactical');
  assert.equal(profileOf({style: 'signatureV2', look: 'tactical'} as any), 'tactical');
  assert.ok(NOW.p.px >= LIMIT.px);
});
test('overload: the one defender with two men', () => {
  const O = (id: string, x: number, y: number) => ({id, p: [x, y] as V2});
  assert.deepEqual(twoMen([O('O1', 0, 0), O('O2', 3, 0), O('O3', 9, 0)], [O('X1', 1.4, 0.4), O('X2', 9, 1)])?.d, 'X1');
  assert.equal(twoMen([O('O1', 0, 0), O('O2', 9, 0)], [O('X1', 0, 1), O('X2', 9, 1)]), null);
});
test('lint of the lines: accepts the code, finds every way to break it', () => {
  const where = whereOf({O2: [[0, 0, 0], [9, 0, 0]], O4: [[0, 6, 4], [9, 6, 4]], X3: [[0, 3, 5], [9, 3, 5]], X4: [[0, 1, 1], [9, 1, 1]], X1: [[0, -2, 5], [9, -2, 5]]}), F = (painter: string, args: any, clip: [number, number] = [0, 2], beat?: string) => ({painter, args, clip, beat});
  const lint = (shot: any) => lintLines({duration: 4, style: 'tacticalPro', ...shot}, {where}).map((f) => `${f.level} ${f.rule}`), ok = (shot: any) => assert.deepEqual(lint(shot), []), bad = (shot: any, r: string) => assert.ok(lint(shot).includes(r), `${r} not in ${lint(shot).join(', ')}`);
  ok({floor: [F('chase', {d: 'X4', o: 'O4', room: true})], labels: [{text: 'HELP', px: 60}], calm: [{k: 1, in: 0.5, out: 0.5}]});
  bad({floor: [F('chase', {d: 'X4', o: 'O4', at: [-1, 7]})]}, 'FAIL distance');
  ok({floor: [F('chase', {d: 'X4', o: 'O4', at: [3.4, 2.7]})]});
  bad({floor: [F('chase', {d: 'X4', o: 'O4'}, [0, 2], 'a'), F('room', {id: 'O4', by: 'X3'}, [0, 2], 'a')]}, 'FAIL distance');
  bad({floor: [F('bodyRoute', {id: 'X4', dash: [0.3, 0.2]})]}, 'FAIL pass');
  bad({floor: [F('bodyRoute', {id: 'X4', lead: 0.6})]}, 'FAIL future');
  bad({floor: ['a', 'b', 'c'].map((b) => F('chase', {d: 'X4', o: 'O4'}, [0, 2], b))}, 'FAIL amount');
  bad({floor: [F('superiority', {all: true, att: ['O1', 'O2', 'O4'], def: ['X1', 'X3', 'X4']})]}, 'FAIL numbers');
  ok({floor: [F('superiority', {all: true, att: ['O1', 'O2', 'O4'], def: ['X1', 'X3']})]});
  bad({labels: [{text: 'LOB', px: 38}]}, 'WARN words');
  bad({calm: [{k: 1, in: 0.14}]}, 'WARN light');
  bad({floor: [F('lessonSteps', {steps: [{kind: 'help', id: 'X4', from: 0, to: 2, word: 'HELP', at: [-2, 4.6]}]})]}, 'FAIL words');
  ok({floor: [F('lessonSteps', {steps: [{kind: 'help', id: 'X4', from: 0, to: 2, word: 'HELP'}]})]});
});
