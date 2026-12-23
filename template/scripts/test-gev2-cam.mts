// Tests of the camera engine V2 (src/gev2/cam). From template/:
//   node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs --test scripts/test-gev2-cam.mts
// They run on a small invented scene (bodies in the rest pose that slide along tracks), so no baked animation is needed; the last block uses the
// five GEV2 plays when their animations are on this machine.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import module from 'node:module';
import test from 'node:test';
import * as THREE from 'three';
import offRig from '../src/t3d/realism-v3-2/rigs/e2a-off-v32.rig.json';
import {camera3At} from '../src/t3d/camera3d.ts';
import * as cam from '../src/gev2/cam/index.ts';

type V3 = [number, number, number];
const rig = offRig as any, FPS = 30;
/** bodies in the rest pose along straight tracks, ball in the right hand of the holder or on a straight pass */
const scene = (tracks: Record<string, [number, number, number][]>, ball: any[], dur = 4, intel: any[] = []) => {
  const n = Math.round(dur * FPS) + 1, B = rig.bones.length, at = (w: number[][], t: number) => { let i = 0; while (i < w.length - 2 && t > w[i + 1][0]) i++; const a = w[i], b = w[Math.min(w.length - 1, i + 1)], u = b[0] === a[0] ? 0 : Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0]))); return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]; };
  const q = new Int16Array(n * B * 4); for (let f = 0; f < n; f++) rig.bones.forEach((b: any, i: number) => b.R.forEach((v: number, k: number) => { q[(f * B + i) * 4 + k] = Math.round(v * 32767); }));
  const players: any = {}, sc = 0.9, hz = rig.bones[0].head[2] * sc;
  for (const [id, w] of Object.entries(tracks)) { const hips = new Float32Array(n * 3); for (let f = 0; f < n; f++) { const p = at(w, f / FPS); hips.set([p[0], p[1], hz], f * 3); } players[id] = {team: id[0], rig: 'e2a-off-v32', sc, q, hips}; }
  const pos = new Float32Array(n * 3), holder: any[] = [], flight: any[] = [];
  for (let f = 0; f < n; f++) {
    const t = f / FPS, e = ball.find((x) => t >= (x.from0 ?? x.t0) && t < (x.to0 ?? x.t1)) ?? ball[ball.length - 1], hand = (id: string, x: number) => { const p = at(tracks[id], x); return [p[0] - 0.35, p[1] - 0.3, 1.1]; };
    let p = e.type === 'hold' ? hand(e.player, t) : (() => { const a = hand(e.from, e.t0), b = e.to ? hand(e.to, e.t1) : [0, 1.575, 3.05], u = Math.min(1, (t - e.t0) / (e.t1 - e.t0)); return a.map((v, k) => v + (b[k] - v) * u); })();
    pos.set(p, f * 3); const h = e.type === 'hold' ? e.player : null, l = e.type === 'hold' ? null : e.type;
    if (!holder.length || holder[holder.length - 1][1] !== h) holder.push([f, h]); if (!flight.length || flight[flight.length - 1][1] !== l) flight.push([f, l]);
  }
  const play: any = {id: 'test', title: '', duration: dur, players: Object.keys(tracks).map((id) => ({id, team: id[0], role: ''})), tracks, ball: ball.map((e) => ({...e})), marks: {}};
  return cam.stageOf(play, {fps: FPS, n, duration: dur, bones: rig.bones.map((b: any) => b.name), players, ball: {pos, holder, flight}}, {play: 'test', duration: dur, events: intel} as any);
};
const hold = (player: string, a: number, b: number) => ({type: 'hold', player, from0: a, to0: b});
const TR = {O1: [[0, 0.3, 8.8], [4, -2.4, 6.2]], X1: [[0, 0.2, 7.7], [4, -1.9, 5.1]], O5: [[0, -2.5, 6.2], [4, 1.5, 3.6]], X5: [[0, -1.4, 5.4], [4, 0.2, 3.4]], O3: [[0, 6.7, 1.5], [4, 6.7, 1.5]]} as any;
const S0 = scene(TR, [hold('O1', 0, 4)]);
const S1 = scene(TR, [hold('O1', 0, 1.5), {type: 'pass', from: 'O1', to: 'O5', t0: 1.5, t1: 2.1}, hold('O5', 2.1, 4)], 4, [{id: 'c', type: 'screen_impact', t0: 3, t1: 3.6, players: ['O5', 'X1', 'O1'], geometry: {}, score: 0.9, text: '', short: '', how: ''}]);
const orbit = (target: V3, dist: number, pitch: number, yaw: number, fov = 40) => ({type: 'orbit' as const, target, dist, pitch, yaw, fov});
const spec = (camera: any[], o: any = {}) => ({camera, duration: 4, fps: FPS, time: [[0, 0], [4, 4]] as [number, number][], ...o});
const codes = (r: cam.CamReport, l?: string) => new Set(r.findings.filter((f) => !l || f.level === l).map((f) => f.code));

test('the same picture as the renderer (World.ts applyCam, three.js)', () => {
  for (let i = 0; i < 40; i++) {
    const o = {target: [Math.sin(i) * 5, 5 + Math.cos(i * 2) * 4, 1], dist: 4 + (i % 9), pitch: 12 + (i * 7) % 75, yaw: -170 + i * 8.6, fov: 28 + (i % 5) * 5, roll: i % 3 ? 0 : 6} as any;
    const k = camera3At({tracks: {}, duration: 0} as any, [{at: 0, rig: {type: 'orbit', ...o}}], 0, 0), P3 = (p: number[]) => [p[0], p[2], -p[1]] as V3;
    const c = new THREE.PerspectiveCamera(k.fov, 9 / 16, 0.12, 130);
    c.position.set(...P3(k.pos)); c.up.set(...P3(k.up)); c.lookAt(...P3(k.target)); if (k.roll) c.rotateZ((k.roll * Math.PI) / 180); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    const p: V3 = [k.target[0] + 0.7, k.target[1] - 0.6, 1.9], v = new THREE.Vector3(...P3(p)).project(c), q = cam.viewOf(k, 9 / 16)(p);
    assert.ok(Math.abs(q.x - (v.x / 2 + 0.5)) < 1e-6 && Math.abs(q.y - (0.5 - v.y / 2)) < 1e-6, `case ${i}`);
  }
});
test('timeAt is the function of World.ts', () => {
  const src = fs.readFileSync(new URL('../src/gev2/World.ts', import.meta.url), 'utf8'), a = src.indexOf('export const timeAt'), b = src.indexOf('\n};', a) + 3;
  const f = new Function(`${(module as any).stripTypeScriptTypes(src.slice(a, b)).replace('export const', 'const')}; return timeAt;`)();
  const K = [[0, 0.3], [1.6, 1.7], [2.6, 2.35], [5, 4.3]] as [number, number][];
  for (let c = -0.5; c < 6; c += 0.07) assert.ok(Math.abs(f(K, c) - cam.timeAt(K, c)) < 1e-12);
});
test('easing: starts and stops without speed, never overshoots, no step in speed', () => {
  for (const f of [cam.ease, (u: number) => cam.cruise(u, 0.3), (u: number) => cam.cruise(u, 0.42)]) {
    let last = 0, lv = 0;
    assert.ok(Math.abs(f(0)) < 1e-9 && Math.abs(f(1) - 1) < 1e-9 && f(0.002) < 1e-4 && 1 - f(0.998) < 1e-4);
    for (let u = 0.005; u <= 1.0001; u += 0.005) { const x = f(u), v = (x - last) / 0.005; assert.ok(x >= last - 1e-12 && x <= 1 + 1e-9); assert.ok(Math.abs(v - lv) < 0.06, `step in speed at ${u}`); last = x; lv = v; }
  }
});
test('baked keys are the path itself in every frame', () => {
  const p = cam.MOVES.orbit(() => ({target: [0, 4, 1], dist: 9, pitch: 60, yaw: 10, fov: 40}), 2, {by: 40}, S0), K = cam.bake(p, 2, 30);
  for (let i = 0; i <= 60; i++) { const a = camera3At(S0.play, K, i / 30, 0).pos, b = cam.posOf(p(i / 30)); assert.ok(cam.dist(a as V3, b) < 5e-4, `frame ${i}`); }
  assert.equal(cam.bake(() => ({target: [0, 4, 1], dist: 9, pitch: 60, yaw: 10, fov: 40}), 2, 30).length, 1, 'a still camera is one key');
});
test('moves do what they say', () => {
  const o = {target: [0, 5, 1] as V3, dist: 10, pitch: 60, yaw: 0, fov: 40}, still = () => o, at = (m: any, a: any) => (cam.MOVES as any)[m](still, 2, a, S0)(2), P = cam.posOf(o);
  assert.ok(Math.abs(cam.posOf(at('dolly', {by: 2}))[1] - (P[1] - 2)) < 1e-6, 'dolly goes towards the basket');
  assert.ok(cam.posOf(at('truck', {by: 1}))[0] < P[0] - 0.99, 'right on the screen is -x when the basket is up');
  assert.ok(Math.abs(cam.posOf(at('crane', {by: 2}))[2] - P[2] - 2) < 1e-6 && cam.dist(at('crane', {by: 2}).target, o.target) < 1e-9);
  assert.ok(Math.abs(at('pushIn', {k: 0.1}).dist - 9) < 1e-9 && Math.abs(at('pullBack', {k: 0.2}).dist - 12) < 1e-9 && Math.abs(at('orbit', {by: 25}).yaw - 25) < 1e-9);
  let m = 0; const h = cam.MOVES.handheld(still, 5, {}, S0); for (let c = 0; c < 20; c += 0.1) m = Math.max(m, Math.abs(h(c).yaw), Math.abs(h(c).pitch - 60)); assert.ok(m > 0.05 && m < 0.2, 'a breath, not a shake');
});
test('smart framing keeps whole bodies and ball inside the safe area, large and calm', () => {
  const ids = ['O1', 'X1', 'O5', 'X5'], F = cam.frameFor(S0, {ids, window: [0, 4], yaw: [-60, 60], pitch: [50, 65], refs: 2, calm: [0.7, 1.2]});
  let small = 1;
  for (let c = 0; c <= 4; c += 0.1) {
    const v = cam.viewOf(camera3At(S0.play, F.keys, c, c), 9 / 16);
    for (const id of ids) { const P = S0.points(id, c).map(v); for (const q of P) assert.ok(q.x > 0.02 && q.x < 0.98 && q.y > 0.1 && q.y < 0.82, `${id} at ${c}: ${q.x.toFixed(3)} ${q.y.toFixed(3)}`); small = Math.min(small, Math.max(...P.map((q) => q.y)) - Math.min(...P.map((q) => q.y))); }
    const b = v(S0.ball(c)); assert.ok(b.x > 0.02 && b.x < 0.98 && b.y > 0.1 && b.y < 0.82);
  }
  assert.ok(small > 0.15, `smallest ${small}`);
  assert.ok(F.accel < 1.2, `acceleration ${F.accel}`);
  assert.deepEqual(cam.frameFor(S0, {ids, window: [0, 4], yaw: [-60, 60], pitch: [50, 65], refs: 2, calm: [0.7, 1.2]}).keys, F.keys, 'same input, same camera');
});
test('height of the action: the middle of the bodies goes where it is wished, the safe area wins, nobody is lost and the camera stays calm', () => {
  const look = (aim?: number, b = 0.2) => { const f = cam.frameFor(S0, {seconds: 4, time: [[0, 0], [4, 4]], need: () => ({ids: ['O1', 'X1'], ball: true}), yaw: 0, pitch: 58, fov: 40, safe: {b}, goal: 0.2, max: 0.24, aim}), r = cam.checkShots([{spec: spec(f.keys, {cam: {role: 'tactical', essential: [{ids: ['O1', 'X1'], t0: 0, t1: 4}]}}), stage: S0}], {fps: FPS}); return {...r.shots[0], accel: f.accel, cut: r.findings.filter((x) => ['cut-off', 'safe-area', 'ball-out'].includes(x.code)).length}; };
  const free = look(), high = look(0.4), mid = look(0.52), low = look(0.99);
  assert.ok(Math.abs(high.centre - 0.4) < 0.03 && Math.abs(mid.centre - 0.52) < 0.03, `${high.centre.toFixed(2)} ${mid.centre.toFixed(2)}`); assert.ok(mid.below < high.below - 0.08 && mid.above > high.above + 0.08);
  assert.ok(low.below >= 0.185 && low.cut === 0, `feet stay above the subtitle: ${low.below.toFixed(3)}`); assert.equal(high.cut + mid.cut + free.cut, 0); assert.ok(mid.accel <= Math.max(0.9, 1.15 * free.accel), `${mid.accel} ${free.accel}`);
});
test('rim, ball and points said by hand are essential for the whole shot', () => {
  const m = cam.make('elevated', S0, {seconds: 3, time: [[0, 0], [3, 3]], ids: ['O1', 'X1'], rim: true, yaw: [-30, 30]}), plain = cam.make('elevated', S0, {seconds: 3, time: [[0, 0], [3, 3]], ids: ['O1', 'X1'], ball: false, yaw: [-30, 30]});
  for (const c of [0, 1.5, 3]) { const v = cam.viewOf(camera3At(S0.play, m.keys, c, c), 9 / 16)([0, 1.575, 3.05]); assert.ok(v.x > 0.02 && v.x < 0.98 && v.y > 0.05 && v.y < 0.8, `rim at ${v.x.toFixed(2)} ${v.y.toFixed(2)}`); assert.equal(m.framing.need(c).rim, true); assert.equal(plain.framing.need(c).ball, false); }
});
test('cover: ball handler and his man in the lower two thirds, free hall over their heads, never straight behind him', () => {
  const m = cam.make('cover', S0, {seconds: 2, time: [[0, 0], [2, 1.2]], ids: ['O1'], key: 0.6}), y = cam.behindYaw(S0, 'O1', 0.6), a = Math.abs(((m.framing.yaw[0] - y + 540) % 360) - 180);
  assert.ok(a >= 22.9 && a <= 33.1, `${a} degrees from behind`);
  for (const c of [0, 1, 2]) { const v = cam.viewOf(camera3At(S0.play, m.keys, c, c * 0.6), 9 / 16); for (const id of ['O1', 'X1']) for (const q of S0.points(id, c * 0.6).map(v)) assert.ok(q.x > 0.05 && q.x < 0.95 && q.y > 0.165 && q.y < 0.74, `${id} at ${c}: ${q.x.toFixed(2)} ${q.y.toFixed(2)}`); }
});
test('cover: a ball handler on the wing is seen from the side of half court, so the boards behind the baseline carry the word', () => {
  for (const x of [-6, 6]) { const s = scene({O1: [[0, x, 5], [2, x, 5]], X1: [[0, x * 0.85, 4.4], [2, x * 0.85, 4.4]]} as any, [hold('O1', 0, 2)], 2), m = cam.make('cover', s, {seconds: 2, time: [[0, 0], [2, 1.5]], ids: ['O1']}); assert.ok(m.framing.yaw.every((y) => Math.abs(y) <= 50), `x ${x}: yaw ${m.framing.yaw}`); }
});
test('under: from the floor beside the basket support, ring and the man who finishes in the picture, never inside board or floor', () => {
  const s = scene({O1: [[0, 0.1, 2.6], [1, 0.1, 2.3]], X1: [[0, 1.1, 2.4], [1, 1.1, 2.4]]} as any, [hold('O1', 0, 1)], 1), m = cam.make('under', s, {seconds: 1, time: [[0, 0], [1, 1]], ids: ['O1']});
  assert.ok(m.framing.yaw.every((y) => Math.abs(y) >= 146 && Math.abs(y) <= 162), `yaw ${m.framing.yaw}`);
  for (const c of [0, 0.5, 1]) { const k = camera3At(s.play, m.keys, c, c), v = cam.viewOf(k, 9 / 16), r = v([0, 1.575, 3.05]), p = k.pos as V3; assert.ok(p[2] >= 0.3 && p[2] <= 1.85 && p[1] < 1.2, `camera at ${p.map((x) => x.toFixed(2))}`); assert.equal(cam.obstacle(p, s, c), null);
    for (const q of [r, ...s.points('O1', c).map(v)]) assert.ok(q.x > 0 && q.x < 1 && q.y > 0.02 && q.y < 0.98, `${q.x.toFixed(2)} ${q.y.toFixed(2)}`); }
});
test('a corner far away does not make everybody small: the least important player is left out', () => {
  const F = cam.frameFor(S0, {need: () => ({ids: ['O1', 'X1', 'O3'], ball: true}), window: [0, 4], yaw: 0, pitch: 57, min: 0.17});
  assert.deepEqual(F.need(1).ids, ['O1', 'X1']);
  assert.deepEqual(cam.frameFor(S0, {need: () => ({ids: ['O1', 'X1', 'O3'], ball: true, fixed: true}), window: [0, 4], yaw: 0, pitch: 57}).need(1).ids, ['O1', 'X1', 'O3']);
});
test('the solver chooses the side from which the player is not hidden', () => {
  const s = scene({O1: [[0, 0, 5], [2, 0, 5]], X1: [[0, 0, 6.1], [2, 0, 6.1]], X2: [[0, 0.5, 6.3], [2, 0.5, 6.3]]} as any, [hold('O1', 0, 2)], 2), F = cam.frameFor(s, {ids: ['O1'], ball: false, window: [0, 2], yaw: [-80, 80], pitch: 80, goal: 0.4, max: 0.6});
  assert.ok(F.hidden < 0.05 && s.hidden('O1', 1, cam.posOf(cam.axes(0, 80) && {target: [0, 5, 1], dist: 6, pitch: 80, yaw: 0, fov: 40})) > 0.4, `hidden ${F.hidden}`);
});
test('rules: cuts, line of action, places', () => {
  assert.match(cam.badCut(S1, 1.8)!, /pass O1-O5 in flight/); assert.equal(cam.badCut(S1, 1.4), null); assert.match(cam.badCut(S1, 3.1)!, /contact/); assert.equal(cam.badCut(S1, 2.5), null);
  const g = cam.goodCut(S1, 1.8); assert.ok(cam.badCut(S1, g) === null && Math.abs(g - 1.8) < 0.35);
  const ball: V3 = [0, 8, 1];
  assert.ok(cam.crossesLine({yaw: 50}, {yaw: -50}, ball)); assert.ok(!cam.crossesLine({yaw: 50}, {yaw: 15}, ball)); assert.ok(!cam.crossesLine({yaw: 10}, {yaw: -60}, ball), 'a camera on the axis is neutral');
  assert.equal(cam.obstacle([0, 1.2, 3.4]), 'board'); assert.equal(cam.obstacle([2, 6, 0.05]), 'floor'); assert.equal(cam.obstacle([14, 14, 1.5]), 'stands'); assert.match(cam.obstacle([0.3, 8.8, 1.2], S0, 0)!, /inside O1/);
  assert.equal(cam.obstacle([3, 9, 1.6], S0, 0), null); assert.equal(cam.obstacle([0, 20, 9], S0, 0), null);
});

const good = () => cam.frameFor(S0, {ids: ['O1', 'X1', 'O5'], window: [0, 4], yaw: [-40, 40], pitch: [52, 62], refs: 2, calm: 1});
const judge = (camera: any[], o: any = {}, s = S0) => cam.checkShots([{spec: spec(camera, {cam: {role: 'tactical', essential: [{ids: ['O1', 'X1']}], ...(o.cam ?? {})}, ...(o.spec ?? {})}), stage: s}], {fps: FPS});
test('validator: a good tactical camera has no error', () => { const r = judge(good().keys); assert.equal(r.verdict, 'PASS', JSON.stringify(r.findings)); assert.match(r.note, /NOT an approval/); });
test('validator finds what is wrong on purpose', () => {
  const T: [string, any[], any?][] = [
    ['cut-off', [{at: 0, rig: orbit([4.5, 7, 1], 10, 57, 0)}]],
    ['ball-out', [{at: 0, rig: orbit([4.5, 7, 1], 10, 57, 0)}]],
    ['too-small', [{at: 0, rig: orbit([0, 6, 1], 30, 57, 0)}]],
    ['place', [{at: 0, rig: orbit([0.3, 8.6, 1.1], 0.4, 80, 0)}]],
    ['references', [{at: 0, rig: orbit([0, 12.5, 1], 12, 57, 180)}]],
    ['jump', [{at: 0, rig: orbit([-0.5, 7, 1], 13, 57, 0)}, {at: 2, ease: 'hold', rig: orbit([0.2, 6, 1], 13, 57, 20)}, {at: 2.01, ease: 'linear', rig: orbit([0.2, 6, 1], 13, 57, 20)}]],
    ['too-fast', [{at: 0, rig: orbit([-0.5, 7, 1], 13, 57, 0)}, {at: 1.8, ease: 'linear', rig: orbit([-0.5, 7, 1], 13, 57, 0)}, {at: 2.2, rig: orbit([-0.5, 0, 1], 13, 80, 0)}, {at: 2.6, rig: orbit([-0.5, 7, 1], 13, 57, 0)}]],
  ];
  for (const [code, keys] of T) { const r = judge(keys); assert.ok(codes(r).has(code), `${code} not found: ${[...codes(r)]}`); }
  const wall = scene({O1: [[0, 0, 5], [4, 0, 5]], X1: [[0, 0, 6.1], [4, 0, 6.1]], X2: [[0, 0.45, 6.2], [4, 0.45, 6.2]], X3: [[0, -0.45, 6.2], [4, -0.45, 6.2]]} as any, [hold('O1', 0, 4)]);
  assert.ok(codes(judge([{at: 0, rig: orbit([0, 5, 1], 6, 84, 0)}], {cam: {role: 'action', essential: [{ids: ['O1']}]}}, wall), 'FAIL').has('occluded'));
});
test('validator: a head close to the lens is reported even when the rest of him is below the picture', () => {
  const at = (y: number) => judge([{at: 0, rig: orbit([0.3, 5, 1], 7, 74, 0)}], {}, scene({O1: [[0, 0, 5], [4, 0, 5]], X1: [[0, 0.9, 4.6], [4, 0.9, 4.6]], O5: [[0, 0.3, y], [4, 0.3, y]]}, [hold('O1', 0, 4)]));
  assert.ok(codes(at(10)).has('foreground'), JSON.stringify(at(10).findings)); assert.ok(!codes(at(2)).has('foreground'));
});
test('validator: a subtitle over a face and a word that leaves the picture', () => {
  const S = (target: V3, o: any = {}) => ({spec: spec([{at: 0, rig: orbit(target, 8, 86, 0)}], {time: [[0, 0], [4, 0.01]], cam: {role: 'action', essential: [{ids: ['O1']}]}, ...o}), stage: S0}), h = S0.body('O1', 0).head;
  const cues = [{t0: 1, t1: 3, text: 'He is free.'}], low: V3 = [h[0], h[1], h[2] + 1.45], codesOf = (x: any, c = cues) => codes(cam.checkShots([x], {fps: FPS, cues: c}));
  assert.ok(codesOf(S(low)).has('text-face')); assert.ok(!codesOf(S(low), [{t0: 5, t1: 6, text: 'later'}]).has('text-face')); assert.ok(!codesOf(S([h[0], h[1], h[2]])).has('text-face'));
  const word = (x: number) => S([h[0], h[1], h[2]], {labels: [{text: 'OVERLOAD', on: [x, 8.8], kind: 'floor', clip: [0.5, 3.5]}]});
  assert.ok(codesOf(word(h[0] - 2.2)).has('text-cut')); assert.ok(!codesOf(word(h[0])).has('text-cut'));
});
test('validator: cuts', () => {
  const f = good(), A = (d: number, t0: number, t1: number, yaw: number, dist = 13, o: any = {}) => ({spec: {camera: [{at: 0, rig: orbit([-0.6, 6.4, 1], dist, 60, yaw)}], duration: d, fps: FPS, time: [[0, t0], [d, t1]] as [number, number][], cam: {role: 'tactical', essential: [{ids: ['O1']}], ...o}}, stage: S1});
  const C = (a: any, b: any) => codes(cam.checkShots([a, b], {fps: FPS}));
  void f;
  assert.ok(C(A(1.8, 0, 1.8, 0), A(1.5, 1.8, 3.8, 40)).has('cut-flight'), 'cut during the pass');
  assert.ok(C(A(1.4, 0, 1.4, 0), A(1.5, 1.8, 3.8, 40)).has('cut-flight'), 'shot starts with the ball in the air');
  assert.ok(C(A(3.1, 0, 3.1, 0), A(0.9, 3.1, 3.95, 40)).has('cut-contact'));
  assert.ok(C(A(1.4, 0, 1.4, 0), A(1.5, 1.4, 2.9, 8)).has('jump-cut')); assert.ok(!C(A(1.4, 0, 1.4, 0), A(1.5, 1.4, 2.9, 8, 6)).has('jump-cut'), 'same angle but twice as large is a legal cut');
  assert.ok(C(A(1.4, 0, 1.4, 48), A(1.5, 1.4, 2.9, -48)).has('line')); assert.ok(!C(A(1.4, 0, 1.4, 48), A(1.5, 1.4, 2.9, -48, 13, {allow: ['line']})).has('line'), 'marked exception');
  assert.ok(!C(A(1.4, 0, 1.4, 5), A(1.5, 1.4, 2.9, 45)).has('line')); assert.equal([...C(A(1.4, 0, 1.4, 0), A(1.4, 1.4, 2.8, 40))].filter((c) => /cut|line/.test(c)).length, 0, 'a clean cut is not reported');
});
test('validator: closing card without 3D, exceptions marked at the cut', () => {
  const keys = good().keys, a = {spec: spec(keys, {duration: 1.8, time: [[0, 0], [1.8, 1.8]]}), stage: S1}, b = {spec: spec([{at: 0, rig: orbit([-0.5, 5, 1], 9, 60, 60)}], {duration: 1, time: [[0, 2.2], [1, 2.9]]}), stage: S1};
  const card = {spec: {...spec([]), duration: 2, still: 'navy'} as any, stage: S1}, on = (r: cam.CamReport) => r.findings.filter((f) => f.code === 'cut-flight').length;
  assert.ok(on(cam.checkShots([a, b])) > 0, 'shot 1 ends while the pass is in the air');
  assert.equal(on(cam.checkShots([a, b], {cuts: [{after: 0, type: 'cut', allow: ['flight']}]})), 0);
  const r = cam.checkShots([a, card, b]); assert.equal(r.shots.length, 2); assert.equal(r.cuts.length, 0); assert.deepEqual(r.shots.map((x) => x.shot), [1, 3]); assert.equal(on(r), 0);
  assert.ok(r.findings.filter((f) => f.shot === 3).every((f) => f.clip >= 3.8), 'the card takes its time');
  assert.ok(cam.geometryOf([card])[0].frames.every((f) => f.ball === null && f.words.length === 0));
});
test('geometry for quality control: words on the floor, movement of the camera, overlays on the air', () => {
  const s = S0, rig = {type: 'orbit', target: [0, 5, 1], dist: 14, pitch: 50, yaw: 20, fov: 42} as any, spec: any = {duration: 1, fps: 30, time: [[0, 0], [1, 1]], camera: [{at: 0, rig}],
    floor: [{painter: 'label', args: {text: 'GAP', at: [1, 6], size: 0.6}, t0: 0.2, t1: 0.6}, {painter: 'ring', args: {id: 'O1'}, t0: 0.5}]};
  const g = cam.geometryOf([{spec, stage: s}])[0], f = g.frames[10], w = f.words[0], v = cam.viewOf(cam.camOf({spec, stage: s}, 1 / 3), cam.PORTRAIT)([1, 6, 0]);
  assert.equal(g.frames.length, 30); assert.ok(g.frames.every((q) => q.move === 0));
  assert.ok(Math.abs((w[1] + w[3]) / 2 - v.x) < 0.01 && Math.abs((w[2] + w[4]) / 2 - v.y) < 0.01, 'the box lies around the point');
  // turned to the camera: wider than high, and as wide as three letters are
  assert.ok((w[3] - w[1]) * cam.PORTRAIT > 1.2 * (w[4] - w[2]));
  const [a, b] = g.air.floor.map((q) => q.runs);
  assert.ok(Math.abs(a[0][0] - 0.2) < 0.04 && Math.abs(a[0][1] - 0.63) < 0.05 && Math.abs(b[0][1] - 1) < 0.02);
  const moving = cam.geometryOf([{spec: {...spec, camera: [{at: 0, rig}, {at: 1, ease: 'linear', rig: {...rig, yaw: 30}}]}, stage: s}])[0]; assert.ok(moving.frames.slice(1).every((q) => q.move > 1e-3));
});
test('figures for a quick look: every frame of a clip, court cut at the lens', () => {
  const s = {spec: {camera: [{at: 0, rig: {type: 'orbit', target: [0, 4, 1.2], dist: 6, pitch: 84, yaw: 70, fov: 40}}], duration: 1, fps: 30, cam: {essential: [{ids: ['O1'], t0: 0, t1: 1}]}} as any, stage: S0};
  const F = cam.previs([s], 12, 30), G = cam.previs([s], 4);
  assert.equal(F.length, 30); assert.equal(G.length, 4); assert.ok(Math.abs(F[29].clip - 29 / 30) < 1e-9);
  for (const f of F) {
    const flat = JSON.stringify([f.floor, f.lines.map((l: any[]) => l.filter(Boolean)), f.bodies.map((b: any) => [b.caps, b.shadow])]);
    assert.ok(!/null|NaN/.test(flat)); assert.ok(f.floor[0][1].length >= 3); assert.equal(f.bodies.filter((b: any) => b.need).length, 1);
    for (let i = 1; i < f.bodies.length; i++) assert.ok(f.bodies[i - 1].d >= f.bodies[i].d, 'far to near');
  }
});
test('figures carry the words, the pass arcs and the subtitles of an edit', () => {
  const camera = [{at: 0, rig: orbit([0, 6.5, 1], 17, 66, 0)}], at = {from: 'O1', to: 'O5', taken: true, delay: 0.2, lock: 1};
  const s = {spec: {camera, duration: 4, fps: 30, time: [[0, 0], [4, 0.01]], labels: [{text: 'LOB', on: 'O5', clip: [1, 3]}, {text: 'DRIVE', on: 'O1', clip: [1, 3], px: 38}], fx: [{fx: 'passArc', args: at, clip: [0.5, 3]}]} as any, stage: S0};
  const F = cam.previs([s, s], 80, 10, {starts: [0, 3.5], cues: [{t0: 3.6, t1: 5, text: 'The roller is free.'}]}), one = (c: number) => F[Math.round(c * 10)].over;
  assert.equal(one(0.5).words.length, 0); assert.deepEqual(one(2).words.map((q: any) => q.text), ['LOB', 'DRIVE']); assert.equal(one(3.4).words.length, 0);
  for (const q of one(2).words) assert.ok(q.x - q.w / 2 > 0.04 && q.x + q.w / 2 < 0.96 && q.y > 0.12 && q.y < 0.8, JSON.stringify(q));
  assert.equal(one(0.6).arcs.length, 0); assert.equal(one(1).arcs[0].taken, false); assert.equal(one(2).arcs[0].taken, true);
  const arc = one(2).arcs[0].p, hips = (id: string) => { const q = cam.viewOf(cam.camOf(s, 2), cam.PORTRAIT)(S0.body(id, 0).chest); return [q.x, q.y]; }, [a, b] = [hips('O1'), hips('O5')];
  assert.ok(Math.hypot(arc[0][0] - a[0], arc[0][1] - a[1]) < 0.06 && Math.hypot(arc[24][0] - b[0], arc[24][1] - b[1]) < 0.06, JSON.stringify([arc[0], a, arc[24], b]));
  // the second shot starts half a second before the first one ends: the clip is as long as the piece and cuts in the middle of the transition
  assert.equal(F.length, 75); assert.ok(F.every((q, i) => Math.abs(q.clip - i / 10) < 1e-6)); assert.equal(F.findIndex((q) => q.shot === 2), 38);
  assert.equal(F[41].over.cue, 'The roller is free.'); assert.equal(F[30].over.cue, undefined);
});
test('time ramps are gentle and monotone', () => {
  const K = cam.ramp(0.5, 3.8, 6.2, {at: 3.1, width: 0.8, slow: 0.45});
  let last = -1, lo = 9, hi = 0; for (let c = 0; c < 6.2; c += 0.05) { const t = cam.timeAt(K, c); assert.ok(t >= last); if (last >= 0) { lo = Math.min(lo, (t - last) / 0.05); hi = Math.max(hi, (t - last) / 0.05); } last = t; }
  assert.ok(Math.abs(cam.timeAt(K, 6.2) - 3.8) < 1e-6 && hi < 1.3 && lo > 0.15 && hi / lo < 4, `${lo} ${hi}`);
});

// ---------------------------------------------------------------- V2.1: continuity of a shot list and reading; every rule with a case that is right and one that is wrong
const cut = (S: any, camera: any[], o: any = {}) => ({stage: S, spec: spec(camera, {duration: 2, time: [[0, 0], [2, 2]], ...o})}) as any;
const lies = (L: any[], o: any = {}) => cam.checkContinuity(L, {fps: FPS, ...o}).map((x) => x.code as string);
const still = (r: any) => [{at: 0, rig: r}];
const wide = still(orbit([0, 5, 1.2], 16, 62, 20, 40));
test('continuity: time runs back only with a sign the viewer sees', () => {
  const A = cut(S0, wide), on = cut(S0, wide, {time: [[0, 2], [2, 4]]}), back = cut(S0, wide, {time: [[0, 0.8], [2, 2.8]]});
  assert.deepEqual(lies([A, on]), []);
  assert.deepEqual(lies([A, back]), ['time-back']);
  assert.deepEqual(lies([A, back], {cuts: [{after: 0, type: 'whip', frames: 8}]}), [], 'a transition is a sign');
  assert.deepEqual(lies([A, back], {words: [{t0: 2, t1: 3, text: 'AGAIN'}]}), [], 'a word is a sign');
  assert.deepEqual(lies([A, back], {words: [{t0: 0, t1: 1, text: 'AGAIN'}]}), ['time-back'], 'a word of the shot before is none');
  assert.deepEqual(lies([A, cut(S0, wide, {time: [[0, 0.8], [2, 2.8]], cam: {role: 'action', essential: [], allow: ['replay']}})]), [], 'marked by hand');
  assert.deepEqual(lies([{...A, spec: {...A.spec, style: 'a'}}, {...back, spec: {...back.spec, style: 'b'}}]), [], 'two looks of one moment are a comparison');
  const one = (id: string, t: number) => { const p = S0.body(id, t).hips; return still(orbit([p[0], p[1], 1.5], 2.2, 80, 0, 24)); };
  assert.ok(!lies([cut(S0, one('O3', 2)), cut(S0, one('X5', 1.5), {time: [[0, 1.5], [0.2, 1.7]], duration: 0.2})]).includes('time-back'), 'half a second back and nothing is seen twice');
  assert.ok(lies([cut(S0, one('O3', 2)), cut(S0, one('X5', 0.5), {time: [[0, 0.5], [0.2, 0.7]], duration: 0.2})]).includes('time-back'), 'more than a second back is always told');
});
test('continuity: the attack keeps its direction on the screen', () => {
  const left = cut(S0, still(orbit([-0.5, 5, 1.2], 15, 64, 78, 44))), right = cut(S0, still(orbit([-0.5, 5, 1.2], 15, 64, -78, 44)), {time: [[0, 2], [2, 4]]}), same = cut(S0, still(orbit([-0.5, 5, 1.2], 15, 64, 50, 44)), {time: [[0, 2], [2, 4]]});
  assert.ok(lies([left, right]).includes('direction'));
  assert.ok(!lies([left, same]).includes('direction'));
  assert.ok(!lies([left, right], {cuts: [{after: 0, allow: ['line']}]}).includes('direction'));
});
test('continuity: three bodies in one column explain nothing', () => {
  const S = scene({O1: [[0, 0, 7], [4, 0, 7]], X1: [[0, 0, 6], [4, 0, 6]], O5: [[0, 0, 5], [4, 0, 5]], X5: [[0, 0.1, 4.2], [4, 0.1, 4.2]]}, [hold('O1', 0, 4)]), meta = {cam: {role: 'action', essential: [{ids: ['O1', 'X1', 'O5']}]}};
  assert.ok(lies([cut(S, still(orbit([0, 5.6, 1], 7, 84, 0)), meta)]).includes('stacked'));
  assert.ok(!lies([cut(S, still(orbit([0, 5.6, 1], 7, 84, 60)), meta)]).includes('stacked'));
});
const LAY = scene({O5: [[0, 0, 7], [1.6, 0, 3.2], [4, 0, 3]], X5: [[0, -3.4, 5], [4, -3.4, 5]]}, [hold('O5', 0, 1.6), {type: 'layup', from: 'O5', t0: 1.6, t1: 2}]);
test('continuity: basket and take-off are seen when he finishes', () => {
  const o = {duration: 3, time: [[0, 0], [3, 3]]}, behind = lies([cut(LAY, still(orbit([0, 3, 1.9], 1.63, 137, 0, 64)), o)]), side = lies([cut(LAY, still(orbit([0, 2.6, 1.8], 7, 84, 90, 50)), o)]);
  assert.ok(behind.includes('basket-hidden') && behind.includes('take-off'), behind.join());
  assert.ok(!side.includes('basket-hidden') && !side.includes('take-off'), side.join());
});
test('continuity: a distance is not seen from its own direction', () => {
  const S = scene({O3: [[0, 5, 5], [4, 5, 5]], X4: [[0, 3, 4], [4, 3, 4]]}, [hold('O3', 0, 2), {type: 'shot', from: 'O3', t0: 2, t1: 3}], 4, [{id: 'o', type: 'open_shooter', t0: 1.2, t1: 2.2, players: ['O3', 'X4'], geometry: {}, score: 1, text: '', short: '', how: ''}]);
  const yaw = (Math.atan2(-2, 1) * 180) / Math.PI, o = {duration: 3, time: [[0, 0], [3, 3]], cam: {role: 'tactical', essential: [{ids: ['O3', 'X4']}]}};
  assert.ok(lies([cut(S, still(orbit([4, 4.5, 1], 9, 76, yaw, 40)), o)]).includes('flat-distance'));
  assert.ok(!lies([cut(S, still(orbit([4, 4.5, 1], 9, 76, yaw + 75, 40)), o)]).includes('flat-distance'));
});
test('continuity: a hand far behind the ball does not lie on it', () => {
  const S = scene({O1: [[0, 0, 7], [4, 0, 7]], X1: [[0, 0.9, 5.4], [4, 0.9, 5.4]]}, [hold('O1', 0, 4)]), b = S.ball(1), h = S.body('X1', 1).hand[0], d = Math.hypot(h[0] - b[0], h[1] - b[1], h[2] - b[2]), f = [0, 1, 2].map((i) => (h[i] - b[i]) / d);
  assert.ok(d > 1, `${d}`);
  const pitch = (Math.acos(-f[2]) * 180) / Math.PI, yaw = (Math.atan2(f[0], -f[1]) * 180) / Math.PI;
  assert.ok(lies([cut(S, still(orbit(b as V3, 12, pitch, yaw, 34)))]).includes('false-touch'), JSON.stringify({d, pitch, yaw}));
  assert.ok(!lies([cut(S, still(orbit(b as V3, 12, pitch, yaw + 40, 34)))]).includes('false-touch'));
});
const FREE = scene({O1: [[0, -3, 7], [4, -3, 7]], X1: [[0, -2.6, 6], [4, -2.6, 6]], O3: [[0, 6.6, 1.6], [4, 6.6, 1.6]], X4: [[0, 5, 2.4], [2, 0.4, 4], [4, 4.2, 2.6]]}, [hold('O1', 0, 2), {type: 'pass', from: 'O1', to: 'O3', t0: 2, t1: 2.8}, hold('O3', 2.8, 4)], 4, [{id: 'h', type: 'help_commit', t0: 1.6, t1: 2.2, players: ['X4', 'O1', 'O3'], geometry: {}, score: 1, text: '', short: '', how: ''}]);
test('the man who becomes free is essential 0.8 s before it happens, and the continuity rule wants him in the picture', () => {
  assert.deepEqual(cam.freeSoon(FREE, 0.7).map((x) => x.id), []);
  assert.ok(cam.freeSoon(FREE, 0.9).some((x) => x.id === 'O3' && x.used));
  assert.ok(cam.essentialNow(FREE, 0.9).ids.includes('O3'));
  const o = {duration: 3, time: [[0, 0], [3, 3]], cam: {role: 'tactical', essential: [{ids: ['O1']}]}};
  assert.ok(lies([cut(FREE, still(orbit([-3, 6.6, 1], 8, 66, 0, 34)), o)]).includes('free-late'));
  assert.ok(!lies([cut(FREE, still(orbit([1.6, 4.6, 1], 17, 62, 70, 44)), o)]).includes('free-late'));
  assert.ok(!lies([cut(FREE, still(orbit([-3, 6.6, 1], 8, 66, 0, 34)), {...o, cam: {...o.cam, allow: ['free']}})]).includes('free-late'));
});
test('a turn of the camera is slow enough for the eye, the first and the last picture stay', () => {
  const p = (c: number) => ({target: [0, 5, 1] as V3, dist: 12, pitch: 62, yaw: 120 * cam.ease(Math.max(0, Math.min(1, (c - 1.5) / 1))), fov: 38}), L = cam.limitTurn(p, 6, 35, 30);
  assert.ok(L.before > 100 && L.peak <= 35 && !L.short, JSON.stringify([L.before, L.peak]));
  assert.ok(Math.abs(L.path(0).yaw - p(0).yaw) < 1.5 && Math.abs(L.path(6).yaw - p(6).yaw) < 1.5);
  assert.ok(cam.limitTurn(p, 2.6, 35, 30).short || cam.limitTurn(p, 2.6, 35, 30).peak <= 35, 'when the shot is too short it says so');
  const keys = (q: (c: number) => any) => cam.bake(q, 6, 30), o = {duration: 6, time: [[0, 0], [6, 4]]};
  assert.ok(lies([cut(S0, keys(p), o)]).includes('whip') && !lies([cut(S0, keys(L.path), o)]).includes('whip'));
  assert.ok(!lies([cut(S0, keys(p), o)], {blur: true}).includes('whip'), 'motion blur of the renderer allows it');
});
test('V2.1 tactical views: nearly frontal and still, the wing view for a play as wide as the court', () => {
  const t = {seconds: 3, time: [[0, 0], [3, 3]] as [number, number][]}, main = cam.make('tacticalMain', FREE, t), wing = cam.make('tacticalWing', FREE, t), best = cam.bestTactical(FREE, t);
  assert.ok(main.keys.every((k: any) => Math.abs(k.rig.yaw) <= 15.01), 'the main view is frontal');
  assert.ok(wing.framing.mean > 1.2 * main.framing.mean, `${wing.framing.mean} ${main.framing.mean}`);
  assert.notEqual(best.name, 'tacticalMain'); assert.ok(best.framing.mean >= wing.framing.mean - 0.02); assert.match(main.hint ?? '', /too narrow/);
  for (const m of [main, wing, best]) assert.ok(!lies([{stage: FREE, spec: spec(m.keys, {duration: 3, time: t.time, cam: {role: 'tactical', essential: cam.essentialOf(m.framing, (c: number) => c)}})}]).some((x) => x === 'free-late' || x === 'whip'));
});
test('V2.1 social views solve on every scene and never turn faster than 35 degrees per second', () => {
  for (const n of ['socialLow', 'socialTrack', 'socialShoulder', 'socialOrbit', 'socialDribble', 'socialRim'] as cam.PresetName[]) for (const S of [S1, LAY]) {
    const m = cam.make(n, S, {seconds: 2.4, time: [[0, 0.2], [2.4, 2.4]]});
    assert.ok(m.keys.length > 60 && m.framing.mean > 0.2, `${n} ${m.framing.mean}`);
    assert.ok(!lies([{stage: S, spec: spec(m.keys, {duration: 2.4, time: [[0, 0.2], [2.4, 2.4]]})}]).includes('whip'), n);
  }
});

// ---------------------------------------------------------------- real plays (when their bodies are baked on this machine)
const DIR = process.env.GEV2_ANIM ?? '/tmp/gev2/anim', IDS = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation'].filter((id) => fs.existsSync(`${DIR}/${id}.anim.json`));
test('automatic direction of the GEV2 plays obeys the rules of the cut', {skip: !IDS.length}, () => {
  const all: [string, cam.DirectorStyle][] = [...IDS.map((i) => [i, 'signature'] as [string, cam.DirectorStyle]), ...(IDS.length === 5 ? [['gev2-hammer', 'cinematic'], ['gev2-zone23', 'cinematic'], ['gev2-spain', 'tactical']] as [string, cam.DirectorStyle][] : [])];
  for (const [id, style] of all) {
    const rd = (f: string) => JSON.parse(fs.readFileSync(f, 'utf8')), s = cam.stageOf(rd(`tactical/plays/${id}.json`), cam.parseLite(rd(`${DIR}/${id}.anim.json`)), rd(`tactical/plays/${id}.intel.json`));
    const r = cam.autoShots(s.play, s.intel!, {anim: s.anim, style, seconds: 22}), rep = cam.checkShots(r.shots.map((x) => ({spec: x as any, stage: s})));
    assert.deepEqual(r.shots.map((x) => x.cam.beat), ['where', 'action', 'detail', 'payoff', 'replay']);
    assert.deepEqual(rep.findings.filter((f) => f.level === 'FAIL'), [], `${id} ${style}`);
    const total = r.shots.reduce((a, x) => a + x.duration, 0); assert.ok(total > 17 && total < 28, `${id}: ${total} s`);
  }
});
