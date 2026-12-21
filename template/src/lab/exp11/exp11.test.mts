// exp11 analytics tests (plain asserts, no framework):
//   cd template && node --experimental-strip-types src/lab/exp11/exp11.test.mts
// Synthetic fixtures check each rule in isolation; real plays check agreement with what the play files state
// (ball events, marks.decision of the branch-engine variants) and with the existing vis3 numbers.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import {viState} from '../vi/analytics.ts';
import {openArea, spaceField} from '../vis3/space.ts';
import {TR, heightOf, terrainAt, terrainColumns, terrainOf, terrainRings, usefulW} from './terrain.ts';
import {CH, alpha33, arcLength, chronoPlan, keyPlayers, minGhostGap, pathOf, strobeTimes} from './chrono.ts';
import {COVER, TREE_SAFE, chronoPoints, fitOrbit, labelAspect, labelRects, overshoot, project, treeCamFit, treeKeepPoints, yawOf} from './frame33.ts';
import {camera3At, toCam} from '../../t3d/camera3d.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
import {FUTSAL, HANDBALL, SCENES, distToGoalLine, fieldOn, primPoints} from './courts.ts';
import type {CourtSpec} from './courts.ts';
import {along, buildTree, divergence, labelAnchors, outcomeOf, revealAt, simplify} from './dtree.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const PLAYS = path.join(here, '..', '..', '..', 'tactical', 'plays');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(PLAYS, `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };

let synthN = 0;
type Spot = [number, number] | [[number, number], [number, number]];
const synth = (spots: Record<string, Spot>, holder = 'O1', dur = 2): Play => {
  const tracks: Play['tracks'] = {};
  for (const [id, s] of Object.entries(spots)) {
    if (Array.isArray(s[0])) { const [a, b] = s as [[number, number], [number, number]]; tracks[id] = [[0, a[0], a[1]], [dur, b[0], b[1]]]; }
    else { const p = s as [number, number]; tracks[id] = [[0, p[0], p[1]], [dur, p[0], p[1]]]; }
  }
  return {id: `exp11-synth-${++synthN}`, title: 'synth', duration: dur, marks: {},
    players: Object.keys(spots).map((id) => ({id, team: id[0] as 'O' | 'X', role: 'x'})),
    tracks, ball: [{type: 'hold', player: holder, from: 0, to: dur}]} as unknown as Play;
};
const flat = (play: Play, t: number) => viState(play, t, (_p, id, _t, f) => f.players[id].facing);

// ================================================================ EXPERIMENT 1: terrain
test('heightOf: 0 for defence space, monotonic, saturates at hMax, scaled by the useful weight', () => {
  assert.equal(heightOf(-1), 0); assert.equal(heightOf(0), 0);
  assert.ok(heightOf(0.3) < heightOf(0.6) && heightOf(0.6) < heightOf(1.2));
  assert.ok(Math.abs(heightOf(TR.mSat) - TR.hMax) < 1e-9 && Math.abs(heightOf(9) - TR.hMax) < 1e-9);
  assert.ok(Math.abs(heightOf(0.6, 0.5) - heightOf(0.6) / 2) < 1e-9);
});
test('usefulW: 1 inside the arc, 0 behind the backboard / out of bounds / far from the rim', () => {
  assert.equal(usefulW([0, 5]), 1); assert.equal(usefulW([0, 0.2]), 0); assert.equal(usefulW([7.4, 3]), 0); assert.equal(usefulW([0, 10.4]), 0);
});
test('terrain: a lone attacker in the corner raises a hill there; a defender standing on him flattens it', () => {
  const alone = synth({O1: [-6, 1.5], X1: [6, 8]});
  const marked = synth({O1: [-6, 1.5], X1: [-5.6, 1.6]});
  const ta = terrainOf(spaceField(flat(alone, 0))), tm = terrainOf(spaceField(flat(marked, 0)));
  assert.ok(terrainAt(ta, [-5.5, 2]) > 0.5, `hill ${terrainAt(ta, [-5.5, 2])}`);
  assert.ok(terrainAt(tm, [-5.5, 2]) < terrainAt(ta, [-5.5, 2]) * 0.5);
  assert.ok(terrainAt(ta, [5.5, 7.5]) === 0, 'flat where the defender is');
  assert.ok(ta.volume > tm.volume);
});
test('terrain: grow scales the relief (0 -> flat), heights never exceed hMax, deterministic', () => {
  const p = load('spain-d-drop'), f = spaceField(viState(p, 1.7));
  assert.equal(terrainOf(f, 0).volume, 0);
  const t1 = terrainOf(f), t2 = terrainOf(f), th = terrainOf(f, 0.5);
  assert.deepEqual(Array.from(t1.h), Array.from(t2.h));
  assert.ok(Math.max(...t1.h) <= TR.hMax + 1e-9);
  assert.ok(Math.abs(th.volume - t1.volume / 2) < 0.05);
});
test('terrain rings: stacked by level (higher margin = higher ring), all inside useful space', () => {
  const p = load('spain-d-drop'), f = spaceField(viState(p, 1.7));
  const r = terrainRings(f);
  assert.ok(r.length >= 2);
  for (let i = 1; i < r.length; i++) assert.ok(r[i].z > r[i - 1].z && r[i].level > r[i - 1].level);
  for (const ring of r) for (const [a, b] of ring.segs) assert.ok(usefulW([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) > 0.05);
});
test('terrain agrees with vis3: offence volume and open area both grow from the ball screen (0.85) to the back screen (1.7)', () => {
  const p = load('spain-d-drop');
  const f0 = spaceField(viState(p, 0.85)), f1 = spaceField(viState(p, 1.7));
  assert.ok(openArea(f1) > openArea(f0));
  assert.ok(terrainOf(f1).volume > terrainOf(f0).volume * 1.5, `${terrainOf(f0).volume} -> ${terrainOf(f1).volume}`);
  const cols = terrainColumns(f1);
  assert.ok(cols.length >= 1 && cols[0].key === 'pocket:L wing' && cols[0].h > 0.5 && cols[0].h <= TR.colMax);
  assert.equal(new Set(cols.map((c) => c.key)).size, cols.length, 'unique column keys');
});
test('terrain is temporally smooth (no jumps between consecutive 30 fps frames)', () => {
  const p = load('spain-d-drop');
  let prev = terrainOf(spaceField(viState(p, 0.3))).volume, worst = 0;
  for (let t = 0.3 + 1 / 30; t < 3.0; t += 1 / 30) { const v = terrainOf(spaceField(viState(p, t))).volume; worst = Math.max(worst, Math.abs(v - prev)); prev = v; }
  assert.ok(worst < 1.0, `max volume step per frame ${worst} m^3`);
});

// ================================================================ EXPERIMENT 2: chronophotography
test('strobeTimes: evenly spaced in ARC LENGTH on an accelerating path (not in time), ends included', () => {
  const f = (t: number): [number, number, number] => [t * t, 0, 0]; // x = t^2 on [0, 2]: 4 m, accelerating
  const ts = strobeTimes(f, 0, 2, 1, 10, true);
  assert.equal(ts.length, 5); assert.equal(ts[0], 0); assert.equal(ts[ts.length - 1], 2);
  const xs = ts.map((t) => t * t);
  for (let i = 1; i < xs.length; i++) assert.ok(Math.abs(xs[i] - xs[i - 1] - 1) < 0.03, `gap ${xs[i] - xs[i - 1]}`);
  assert.ok(ts[1] - ts[0] > ts[4] - ts[3], 'time gaps shrink as the mover speeds up');
});
test('strobeTimes: a player standing still gives one instant (no ghost pile-up); max is honoured', () => {
  assert.deepEqual(strobeTimes(() => [1, 1, 0], 0, 3, 0.5, 7, true), [3]);
  assert.ok(strobeTimes((t) => [t * 10, 0, 0], 0, 3, 0.1, 7, true).length === 7);
});
test('arcLength / pathOf: straight line length exact', () => {
  const pts = pathOf((t) => [3 * t, 4 * t, 0], 0, 1);
  assert.ok(Math.abs(arcLength(pts)[pts.length - 1] - 5) < 1e-9);
});
test('chrono on spain-d-drop: key players = ball handler first, ghosts never overlap, opacity rises with time', () => {
  const p = load('spain-d-drop');
  const ks = keyPlayers(p, 0.4, 2.6);
  assert.equal(ks[0], 'O1'); assert.ok(ks.length <= 3);
  const plan = chronoPlan(p, 0.4, 2.6);
  assert.ok(plan.ghosts.length >= 6 && plan.beads.length >= 6);
  assert.ok(minGhostGap(p, plan) >= CH.minGap, `min gap ${minGhostGap(p, plan)}`);
  for (const id of plan.players) {
    const g = plan.ghosts.filter((x) => x.id === id);
    for (let i = 1; i < g.length; i++) assert.ok(g[i].t > g[i - 1].t && g[i].alpha >= g[i - 1].alpha);
  }
  for (const b of plan.beads) assert.deepEqual(b.p, sample(p, b.t).ball.pos, 'beads are exact sampler positions');
});
test('chrono build-up: upTo shows only the past (and never ghosts the live body)', () => {
  const p = load('spain-d-drop');
  const full = chronoPlan(p, 0.4, 2.6), half = chronoPlan(p, 0.4, 2.6, {upTo: 1.5});
  assert.ok(half.ghosts.length < full.ghosts.length && half.ghosts.every((g) => g.t < 1.5 - 0.1));
  assert.ok(half.beads.every((b) => b.t < 1.5));
});

// ================================================================ EXPERIMENT 3: decision tree
const VAR = ['drop', 'switch', 'blitz', 'hedge'].map((c) => load(`lab-s2-pnr-${c}`));
test('divergence: the 4 variants first differ by > 1 cm just AFTER marks.decision (1.352 s; bodies accelerate from it), never before', () => {
  const dv = divergence(VAR);
  assert.ok(dv.t >= 1.352 - 1 / 30 && dv.t <= 1.352 + 0.15, `t ${dv.t}`);
  assert.ok(dv.maxBefore < 0.01, `prefix diff ${dv.maxBefore}`);
});
test('outcomes read from the ball events: drop O1 jumper, switch O5 layup, blitz O3 three after 2 passes, hedge O5 layup', () => {
  const o = VAR.map((p) => outcomeOf(p, 1.352));
  assert.deepEqual(o.map((x) => [x.coverage, x.finisher, x.kind, x.passes]),
    [['DROP', 'O1', 'JUMPER', 0], ['SWITCH', 'O5', 'LAYUP', 1], ['BLITZ', 'O3', 'THREE', 2], ['HEDGE', 'O5', 'LAYUP', 1]]);
  assert.equal(o[2].answer, 'KICK-OUT');
});
test('tree: every branch starts at the root (ball at T) and ends at the finisher; labels never overlap', () => {
  const tr = buildTree(VAR);
  assert.equal(tr.branches.length, 4);
  for (const b of tr.branches) {
    assert.ok(Math.hypot(b.path[0][0] - tr.root[0], b.path[0][1] - tr.root[1]) < 0.05);
    const e = b.path[b.path.length - 1], fin = b.outcome.at;
    assert.ok(Math.hypot(e[0] - fin[0], e[1] - fin[1]) < 1.0, `${b.id} end ${e} vs finisher ${fin}`);
  }
  const an = labelAnchors(tr);
  for (let i = 0; i < an.length; i++) for (let j = i + 1; j < an.length; j++)
    assert.ok(Math.abs(an[i][0] - an[j][0]) >= 3.4 || Math.abs(an[i][1] - an[j][1]) >= 1.35 - 1e-6, `labels ${i} ${j}`);
  assert.throws(() => buildTree([VAR[0]]));
});
test('geometry helpers: simplify keeps the ends and drops collinear points; along/revealAt clamp', () => {
  assert.deepEqual(simplify([[0, 0], [1, 0.01], [2, 0], [3, 0]]), [[0, 0], [3, 0]]);
  assert.equal(simplify([[0, 0], [1, 1], [2, 0]]).length, 3);
  assert.deepEqual(along([[0, 0], [2, 0]], 0.5).at, [1, 0]);
  assert.deepEqual(along([[0, 0], [2, 0]], 2).at, [2, 0]);
  const tr = buildTree(VAR), b = tr.branches[2];
  assert.equal(revealAt(b, tr.T, 0), 0); assert.equal(revealAt(b, tr.T, 99), 1);
});

// ================================================================ EXPERIMENT 4: sport-agnostic
test('fieldOn = vis3 spaceField exactly when given the basketball bounds (one model, many courts)', () => {
  const p = load('spain-d-drop'), s = viState(p, 1.7);
  const BB = {...HANDBALL, id: 'bb', x0: -7.5, x1: 7.5, y0: 0, y1: 10.5} as CourtSpec;
  const bodies = [...s.off.map((id) => ({id, team: 'O' as const, p: s.pos[id], v: s.vel[id]})), ...s.def.map((id) => ({id, team: 'X' as const, p: s.pos[id], v: s.vel[id]}))];
  const a = fieldOn(BB, bodies), b = spaceField(s);
  assert.equal(a.nx, b.nx); assert.equal(a.ny, b.ny);
  assert.deepEqual(Array.from(a.m), Array.from(b.m));
});
test('court specs: every line inside the court bounds; dimensions (6 m area, 9 m line, 3 m goal) as specified', () => {
  for (const sp of [HANDBALL, FUTSAL]) for (const pr of sp.lines) for (const q of primPoints(pr))
    assert.ok(q[0] >= sp.x0 - 1e-6 && q[0] <= sp.x1 + 1e-6 && q[1] >= sp.y0 - 1e-6 && q[1] <= sp.y1 + 1e-6, `${sp.id} ${q}`);
  const arcs6 = HANDBALL.lines.filter((l) => l.k === 'arc' && l.r === 6 && !l.dash).length, arcs9 = HANDBALL.lines.filter((l) => l.k === 'arc' && l.r === 9 && l.dash).length;
  assert.equal(arcs6, 2); assert.equal(arcs9, 2); assert.equal(HANDBALL.goalW, 3);
  assert.ok(Math.abs(distToGoalLine([0, 6], 1.5) - 6) < 1e-9 && Math.abs(distToGoalLine([1.5 + 6 * Math.cos(Math.PI / 4), 6 * Math.sin(Math.PI / 4)], 1.5) - 6) < 1e-9);
});
test('rules-aware useful space: handball goal area is never terrain (attackers may not stand in it); futsal area is', () => {
  const hb = SCENES.handball, fu = SCENES.futsal;
  const th = terrainOf(fieldOn(hb.spec, hb.bodies), 1, hb.spec.useful, 1);
  for (const c of [[0, 3], [-3, 4], [2.5, 5.5]] as [number, number][]) assert.equal(terrainAt(th, c), 0, `goal area ${c}`);
  assert.ok(th.volume > 0);
  assert.ok(fu.spec.useful([0, 3]) > 0 && hb.spec.useful([0, 3]) === 0);
});
test('futsal: the spinning pivot owns space toward the back post; terrain peak is offence space', () => {
  const fu = SCENES.futsal, f = fieldOn(fu.spec, fu.bodies), t = terrainOf(f, 1, fu.spec.useful, 1);
  assert.ok(t.volume > 5 && t.peak.h > 0.3);
});

// ================================================================ WAVE 3 (chrono33): v33 ghosts, cover mode, tree camera
const VARIDS = ['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz', 'lab-s2-pnr-hedge'];
const VAR_BLITZ = () => load('lab-s2-pnr-blitz');
const TREE_OV: CamKey3[] = [{at: 0, rig: {type: 'orbit', target: [1.4, 4.4, 0.5], dist: 22, pitch: 26, yaw: 0, fov: 50}}];
/** the 6 s tree clip exactly as make_jobs.py writes it (t0 1.352, t1 8.4, rate 1.4, hold 0.9) and Exp11Lab plays it */
const CLIP = {t0: 1.352, t1: 8.4, rate: 1.4, hold: 0.9};
const clipPts = () => { const nF = Math.ceil((((CLIP.t1 - CLIP.t0) / CLIP.rate) + CLIP.hold) * 30) + 1;
  return Array.from({length: nF}, (_, f) => Math.min(CLIP.t1, CLIP.t0 + Math.max(0, f / 30 - CLIP.hold) * CLIP.rate)); };
test('project(): matches the pinhole (target at screen centre, up is up, behind = z < 0)', () => {
  const cam = toCam({target: [0, 5, 0], dist: 10, pitch: 40, yaw: 0, fov: 40});
  const c = project(cam, [0, 5, 0]); assert.ok(Math.abs(c.x - 540) < 1e-6 && Math.abs(c.y - 960) < 1e-6 && c.z > 0);
  assert.ok(project(cam, [0, 5, 2]).y < 960, 'higher point higher on screen');
  assert.ok(project(cam, [0, 2, 0]).y < 960, 'basket side (y -> endline) at the top with yaw 0');
  assert.ok(project(cam, cam.pos.map((v, i) => v + (cam.pos[i] - cam.target[i])) as [number, number, number]).z < 0);
});
test('labelAspect is conservative vs the textTex plate (>= (0.45 em/char + 0.7) / 1.5) and grows with the text', () => {
  for (const t of ['DECISION 1.35 s', 'BLITZ → KICK-OUT', 'DROP → PULL-UP']) assert.ok(labelAspect(t) >= ((0.45 * [...t.replace(/ /g, '')].length) + 0.7) / 1.5, t);
  assert.ok(labelAspect('BLITZ → KICK-OUT TO THE CORNER') > labelAspect('BLITZ → KICK-OUT'));
});
test('decision tree FIXED camera: every label plate (root + 4 branches), branch end and the root inside TREE_SAFE on EVERY frame of the 6 s clip', () => {
  const tr = buildTree(VARIDS.map(load)), chosen = 'lab-s2-pnr-blitz';
  const pts = clipPts();
  assert.ok(pts.length >= 170 && pts.length <= 185, `clip frames ${pts.length}`);
  let worst = 0, prevD = -1, maxJump = 0;
  for (const pt of pts) {
    const ov = camera3At(VAR_BLITZ(), TREE_OV, pt, pt);
    const cam = treeCamFit(tr, chosen, pt, ov);
    const keep = treeKeepPoints(tr, chosen, yawOf(cam));
    worst = Math.max(worst, overshoot(cam, keep, TREE_SAFE));
    const d = Math.hypot(cam.pos[0] - cam.target[0], cam.pos[1] - cam.target[1], cam.pos[2] - cam.target[2]);
    if (prevD > 0) maxJump = Math.max(maxJump, Math.abs(d - prevD));
    prevD = d;
  }
  assert.equal(worst, 0, `labels out of the safe area by ${worst.toFixed(1)} px`);
  assert.ok(maxJump < 0.25, `camera distance jumps ${maxJump.toFixed(3)} m between frames`);
});
test('decision tree LEGACY chase (wave 2) really did lose the tree: some frame has a label outside the safe area (the bug this fixes)', () => {
  const tr = buildTree(VARIDS.map(load)), chosen = 'lab-s2-pnr-blitz';
  const b = tr.branches.find((x) => x.id === chosen)!;
  // wave-2 chase at the end of the clip (u = 1): 6.5 m back, z 10.5, fov 46, looking ahead on the branch
  const end = b.path[b.path.length - 1];
  const target: [number, number, number] = [end[0] * 0.8, end[1] * 0.85 + 0.3, 0.3];
  const cam = {pos: [target[0], target[1] - 6.5 + 4.5, 10.5] as [number, number, number], target, up: [0, 0, 1] as [number, number, number], fov: 46};
  assert.ok(overshoot(cam, treeKeepPoints(tr, chosen, yawOf(cam)), TREE_SAFE) > 0);
});
test('labelRects: plates inside |x| <= 5.4, chosen plate taller, corners form the plate (w x h)', () => {
  const tr = buildTree(VARIDS.map(load));
  const rs = labelRects(tr, 'lab-s2-pnr-blitz', 0);
  assert.equal(rs.length, 5);
  for (const r of rs) for (const c of r.corners) assert.ok(Math.abs(c[0]) <= 5.4 + 1e-9, `${r.key} ${c}`);
  assert.ok(rs.find((r) => r.key === 'lab-s2-pnr-blitz')!.h > rs.find((r) => r.key === 'lab-s2-pnr-drop')!.h);
  const r = rs[1]; assert.ok(Math.abs(Math.hypot(r.corners[1][0] - r.corners[0][0], r.corners[1][1] - r.corners[0][1]) - r.w) < 1e-9);
});
/** the cover jobs of tools/lab/exp11/make_jobs.py (kept identical: id, window, players, camera base) */
const COVERS: [string, number, number, {pitch: number; yaw: number; fov: number}, string[]][] = JSON.parse(fs.readFileSync(path.join(here, '..', '..', '..', '..', 'tools', 'lab', 'exp11', 'covers.json'), 'utf8'))
  .map((c: {playId: string; t0: number; t1: number; cover: {pitch: number; yaw: number; fov: number}; players: string[]}) => [c.playId, c.t0, c.t1, c.cover, c.players]);
test('v33 chrono: fewer ghosts (<= CH.maxGhostsV33 per player), still >= 1.2 m apart, alpha33 ramps inside [aOld33, aNew33]', () => {
  assert.equal(COVERS.length, 3);
  for (const [id, t0, t1, , players] of COVERS) {
    const p = load(id), pl = chronoPlan(p, t0, t1, {maxGhosts: CH.maxGhostsV33, players});
    assert.ok(pl.ghosts.length >= 4, `${id} ghosts ${pl.ghosts.length}`);
    for (const k of pl.players) assert.ok(pl.ghosts.filter((g) => g.id === k).length <= CH.maxGhostsV33);
    assert.ok(minGhostGap(p, pl) >= CH.minGap, `${id} gap`);
    for (const g of pl.ghosts) { const a = alpha33(g.alpha); assert.ok(a >= CH.aOld33 - 1e-9 && a <= CH.aNew33 + 1e-9); }
  }
  assert.equal(alpha33(CH.aOld), CH.aOld33); assert.equal(alpha33(CH.aNew), CH.aNew33);
  // default plan unchanged (wave-2 stills reproduce)
  assert.equal(chronoPlan(load('spain-d-drop'), 0.4, 2.6).ghosts.length, chronoPlan(load('spain-d-drop'), 0.4, 2.6, {maxGhosts: CH.maxGhosts}).ghosts.length);
});
test('cover mode: every ghost, bead, the ball and every live player inside the content zone; title zone (top 720 px) EMPTY; frame filled', () => {
  for (const [id, t0, t1, base, players] of COVERS) {
    const p = load(id), pl = chronoPlan(p, t0, t1, {maxGhosts: CH.maxGhostsV33, players});
    const pts = chronoPoints(p, pl);
    const {orbit, bbox} = fitOrbit(pts, base, COVER.content);
    const cam = toCam(orbit);
    assert.equal(overshoot(cam, pts, COVER.content), 0, `${id} content overshoot`);
    for (const q of pts) assert.ok(project(cam, q).y > COVER.title.y1, `${id} point in title zone`);
    const fill = Math.max((bbox.x1 - bbox.x0) / (COVER.content.x1 - COVER.content.x0), (bbox.y1 - bbox.y0) / (COVER.content.y1 - COVER.content.y0));
    assert.ok(fill > 0.85, `${id} fill ${fill.toFixed(2)}`);
    assert.deepEqual(fitOrbit(pts, base, COVER.content).orbit, orbit, 'deterministic');
  }
});

console.log(`# ${n} tests passed`);
