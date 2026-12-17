// E2A Rebound IQ V2 (2026-12-04): arm / shoulder-girdle metrics on the SOLVED bones (same path as the render:
// realism-v3-3/scene33.athleteV33). Diagnosis of the V1 "robotic arms" and QA of the V2 arms2 opt-in.
//   npx tsx scripts/qc-arms-v33.mts <play.json> --players X7 [--win 1.5:2.1,2.3:3.0] [--json out.json] [--csv out.csv]
// Per frame (120 Hz): clavicle elevation (shoulder joint above the clavicle head, in the chest frame), arm elevation
// (upper arm vs the trunk axis: 0 hanging, 180 overhead), elbow flexion, forearm direction in the chest frame, hand
// heights, palm -> ball surface gap (when the play has a ball near the hands), hand acceleration.
// Per window: scapulohumeral coupling (d clavicle elevation / d arm elevation for arm elevation > 60 deg; human
// shoulders ~0.15-0.35, a rigid yoke 0), forearm stillness (std of the forearm direction in the chest frame, deg:
// a 'fixed forearm' reads < 3), L/R symmetry (mean |hand height L-R| cm, |elbow L-R| deg, timing lag of the hand rise
// in ms by cross-correlation), max hand acceleration, min palm gap at the catch.
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import type {V3} from '../src/tactical/geometry.ts';
import {sample} from '../src/tactical/play.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {fkHeads, palmWorld} from '../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../src/t3d/realism-v3-3/scene33.ts';
import {ballV33, resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const play = JSON.parse(fs.readFileSync(args[0], 'utf8')) as PlayWithActions;
const ids = opt('--players', 'X7').split(',');
const HZ = 120;
const N = Math.round(play.duration * HZ);
const BALL_R = 0.121;
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => mul(a, 1 / (len(a) || 1));
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const deg = (x: number) => (x * 180) / Math.PI;
const ang = (a: V3, b: V3) => deg(Math.acos(Math.max(-1, Math.min(1, dot(norm(a), norm(b))))));
const r1 = (x: number) => Math.round(x * 10) / 10;
const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
const wins = opt('--win', `0:${play.duration}`).split(',').map((w) => w.split(':').map(Number) as [number, number]);
resetV33Caches();

type Row = {t: number; clav: [number, number]; armEl: [number, number]; elbow: [number, number]; fore: [V3, V3]; handZ: [number, number]; gap: [number, number]; acc: [number, number]};
const out: Record<string, unknown> = {play: play.id, hz: HZ, players: {}};
const csv: string[] = ['id,t,clavL,clavR,armElL,armElR,elbowL,elbowR,handZL,handZR,gapL,gapR,accL,accR'];
for (const id of ids) {
  const rig = rigOf(id);
  const rows: Row[] = [];
  const hand: [V3[], V3[]] = [[], []];
  for (let k = 0; k <= N; k++) {
    const t = k / HZ;
    const b = sample(play, t).ball;
    const a = athleteV33(play, id, t, rig, {holder: b.holder, pos: b.pos, lag: b.pos});
    const at = fkHeads(rig, a.fr.bones, a.fr.hips, a.sc);
    const chest = at('chest'), neck = at('neck'), pelvis = at('hips');
    const up = norm(sub(neck, chest));
    const side = norm(sub(at('upperarm.L'), at('upperarm.R')));
    const fw = norm(cross(side, up)); // body forward (rest faces -y, left +x: side x up = forward)
    const ball = ballV33(play, t);
    const row: Row = {t, clav: [0, 0], armEl: [0, 0], elbow: [0, 0], fore: [[0, 0, 0], [0, 0, 0]], handZ: [0, 0], gap: [0, 0], acc: [0, 0]};
    ['L', 'R'].forEach((s, i) => {
      const cl = at(`clavicle.${s}`), sh = at(`upperarm.${s}`), el = at(`forearm.${s}`), wr = at(`hand.${s}`);
      const cv = sub(sh, cl);
      row.clav[i] = deg(Math.asin(Math.max(-1, Math.min(1, dot(norm(cv), up)))));
      row.armEl[i] = ang(sub(el, sh), mul(up, -1));
      row.elbow[i] = 180 - ang(sub(sh, el), sub(wr, el));
      const f = norm(sub(wr, el));
      row.fore[i] = [dot(f, side), dot(f, fw), dot(f, up)];
      const palm = palmWorld(rig, a.fr.bones, a.fr.hips, a.sc, s as 'L' | 'R');
      row.handZ[i] = palm[2];
      row.gap[i] = len(sub(palm, ball)) - BALL_R;
      hand[i].push(palm);
      void pelvis;
    });
    rows.push(row);
  }
  for (let k = 1; k < rows.length - 1; k++)
    for (let i = 0; i < 2; i++) rows[k].acc[i] = len(add(sub(hand[i][k + 1], mul(hand[i][k], 2)), hand[i][k - 1])) * HZ * HZ;
  for (const r of rows) csv.push([id, r.t.toFixed(4), ...r.clav.map(r1), ...r.armEl.map(r1), ...r.elbow.map(r1), ...r.handZ.map((z) => z.toFixed(3)), ...r.gap.map((g) => g.toFixed(3)), ...r.acc.map(Math.round)].join(','));
  const sum = wins.map(([a, z]) => {
    const w = rows.filter((r) => r.t >= a && r.t <= z);
    const m = (f: (r: Row) => number) => w.reduce((s, r) => s + f(r), 0) / Math.max(1, w.length);
    // scapulohumeral coupling: regression slope of clavicle elevation on arm elevation, arm elevation > 60 deg
    const coup = [0, 1].map((i) => {
      const p = w.filter((r) => r.armEl[i] > 60);
      if (p.length < 6) return null;
      const mx = p.reduce((s, r) => s + r.armEl[i], 0) / p.length, my = p.reduce((s, r) => s + r.clav[i], 0) / p.length;
      const sxx = p.reduce((s, r) => s + (r.armEl[i] - mx) ** 2, 0);
      if (sxx < 25 * p.length) return {slope: null, range: r1(Math.max(...p.map((r) => r.armEl[i])) - Math.min(...p.map((r) => r.armEl[i])))};
      return {slope: Math.round((p.reduce((s, r) => s + (r.armEl[i] - mx) * (r.clav[i] - my), 0) / sxx) * 1000) / 1000, range: r1(Math.max(...p.map((r) => r.armEl[i])) - Math.min(...p.map((r) => r.armEl[i])))};
    });
    const foreStd = [0, 1].map((i) => {
      const mv = norm(w.reduce((s, r) => add(s, r.fore[i]), [0, 0, 0] as V3));
      return r1(Math.sqrt(m((r) => ang(r.fore[i], mv) ** 2)));
    });
    // timing lag of the hand rise: cross-correlation of the hand-height velocities, +-150 ms
    let best = {lag: 0, c: -Infinity};
    const vz = (i: number) => w.slice(1).map((r, k) => r.handZ[i] - w[k].handZ[i]);
    const v0 = vz(0), v1 = vz(1);
    for (let L = -18; L <= 18; L++) {
      let c = 0;
      for (let k = 0; k < v0.length; k++) if (k + L >= 0 && k + L < v1.length) c += v0[k] * v1[k + L];
      if (c > best.c) best = {lag: L, c};
    }
    return {
      win: [a, z],
      clavMeanDeg: [r1(m((r) => r.clav[0])), r1(m((r) => r.clav[1]))],
      clavRangeDeg: [0, 1].map((i) => r1(Math.max(...w.map((r) => r.clav[i])) - Math.min(...w.map((r) => r.clav[i])))),
      armElMaxDeg: [0, 1].map((i) => r1(Math.max(...w.map((r) => r.armEl[i])))),
      scapuloHumeral: coup,
      elbowMeanDeg: [r1(m((r) => r.elbow[0])), r1(m((r) => r.elbow[1]))],
      elbowMaxDeg: [0, 1].map((i) => r1(Math.max(...w.map((r) => r.elbow[i])))),
      forearmStdDeg: foreStd,
      handHeightDiffCm: r1(m((r) => Math.abs(r.handZ[0] - r.handZ[1])) * 100),
      elbowDiffDeg: r1(m((r) => Math.abs(r.elbow[0] - r.elbow[1]))),
      handRiseLagMs: Math.round((best.lag / HZ) * 1000),
      handAccMax: [0, 1].map((i) => Math.round(Math.max(...w.map((r) => r.acc[i])))),
      palmGapMinCm: [0, 1].map((i) => r1(Math.min(...w.map((r) => r.gap[i])) * 100)),
    };
  });
  (out.players as Record<string, unknown>)[id] = sum;
}
console.log(JSON.stringify(out, null, 1));
if (args.includes('--json')) fs.writeFileSync(opt('--json', ''), JSON.stringify(out, null, 1));
if (args.includes('--csv')) fs.writeFileSync(opt('--csv', ''), csv.join('\n'));
