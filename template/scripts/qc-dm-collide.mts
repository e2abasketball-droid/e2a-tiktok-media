// E2A player-to-player COLLISION QC on the solved skeleton (2026-12-02, Defensive Masterclass V2).
// Usage: npx tsx scripts/qc-dm-collide.mts <play.json> [--motion v33] [--players O1,X1] [--hz 60] [--json]
// Every player is a set of capsules on the solved bones (the same athleteV33 -> fkHeads path the renderer uses):
//   torso pelvis->chest r 0.15, upper chest chest->neck r 0.13, head sphere r 0.115 (centre 0.1 m above the head bone),
//   upper arm r 0.055, forearm r 0.045, hand wrist->palm r 0.045, thigh r 0.085, shin r 0.06.
// For each pair of players and each frame the deepest capsule overlap is reported (depth = r1 + r2 - distance).
// Thresholds: depth <= 0.02 m reads as contact (allowed: hand-check, chest-to-chest bump); > 0.02 m is a visible
// penetration. FAIL when any torso/head/pelvis/thigh pair goes past 0.03 m, or any pair past 0.06 m.
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import type {V3} from '../src/tactical/geometry.ts';
import {sample} from '../src/tactical/play.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {fkHeads, palmWorld} from '../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../src/t3d/realism-v3-3/scene33.ts';
import {resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const play = JSON.parse(fs.readFileSync(args[0], 'utf8')) as PlayWithActions;
const ids = args.includes('--players') ? opt('--players', '').split(',') : play.players.map((p) => p.id);
const HZ = Number(opt('--hz', '60'));
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
/** distance between segments p1q1 and p2q2 (Ericson, Real-Time Collision Detection 5.1.9) */
const segSeg = (p1: V3, q1: V3, p2: V3, q2: V3) => {
  const d1 = sub(q1, p1), d2 = sub(q2, p2), r = sub(p1, p2);
  const a = dot(d1, d1), e = dot(d2, d2), f = dot(d2, r);
  let s = 0, t = 0;
  if (a < 1e-12 && e < 1e-12) return len(r);
  if (a < 1e-12) t = clamp01(f / e);
  else {
    const c = dot(d1, r);
    if (e < 1e-12) s = clamp01(-c / a);
    else {
      const b = dot(d1, d2), den = a * e - b * b;
      s = den > 1e-12 ? clamp01((b * f - c * e) / den) : 0;
      t = (b * s + f) / e;
      if (t < 0) { t = 0; s = clamp01(-c / a); } else if (t > 1) { t = 1; s = clamp01((b - c) / a); }
    }
  }
  return len(sub(add(p1, mul(d1, s)), add(p2, mul(d2, t))));
};
const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
type Cap = {name: string; a: V3; b: V3; r: number; core: boolean};
const capsOf = (id: string, t: number): Cap[] => {
  const rig = rigOf(id);
  const b = sample(play, t).ball;
  const bc = {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos};
  const x = athleteV33(play, id, t, rig, bc);
  const at = fkHeads(rig, x.fr.bones, x.fr.hips, x.sc);
  const s = x.sc / 1; // radii are for the nominal 2.0-2.1 m player; scale with the body
  const head = at('head');
  const C: Cap[] = [
    {name: 'torso', a: at('hips'), b: at('chest'), r: 0.15 * s, core: true},
    {name: 'chest', a: at('chest'), b: at('neck'), r: 0.13 * s, core: true},
    {name: 'head', a: add(head, [0, 0, 0.1 * s]), b: add(head, [0, 0, 0.1 * s]), r: 0.115 * s, core: true},
  ];
  for (const sd of ['L', 'R'] as const) {
    C.push({name: `uarm${sd}`, a: at(`upperarm.${sd}`), b: at(`forearm.${sd}`), r: 0.055 * s, core: false});
    C.push({name: `farm${sd}`, a: at(`forearm.${sd}`), b: at(`hand.${sd}`), r: 0.045 * s, core: false});
    C.push({name: `hand${sd}`, a: at(`hand.${sd}`), b: palmWorld(rig, x.fr.bones, x.fr.hips, x.sc, sd), r: 0.045 * s, core: false});
    C.push({name: `thigh${sd}`, a: at(`thigh.${sd}`), b: at(`shin.${sd}`), r: 0.085 * s, core: true});
    C.push({name: `shin${sd}`, a: at(`shin.${sd}`), b: at(`foot.${sd}`), r: 0.06 * s, core: false});
  }
  return C;
};

resetV33Caches?.();
const N = Math.round(play.duration * HZ);
type Hit = {t: number; a: string; b: string; ca: string; cb: string; depth: number};
const worst: Hit[] = [];
const perPair: Record<string, {max: number; at: number; caps: string; framesOver2: number; framesCoreOver3: number}> = {};
for (let i = 0; i <= N; i++) {
  const t = Math.min(play.duration, i / HZ);
  const caps = new Map(ids.map((id) => [id, capsOf(id, t)] as const));
  for (let m = 0; m < ids.length; m++)
    for (let n = m + 1; n < ids.length; n++) {
      const A = caps.get(ids[m])!, B = caps.get(ids[n])!;
      // quick reject on pelvis distance
      if (len(sub(A[0].a, B[0].a)) > 2.4) continue;
      let best: Hit | null = null, coreBest = 0;
      for (const ca of A)
        for (const cb of B) {
          const d = ca.r + cb.r - segSeg(ca.a, ca.b, cb.a, cb.b);
          if (d > 0 && (!best || d > best.depth)) best = {t, a: ids[m], b: ids[n], ca: ca.name, cb: cb.name, depth: d};
          if (ca.core && cb.core) coreBest = Math.max(coreBest, d);
        }
      const key = `${ids[m]}-${ids[n]}`;
      const P = (perPair[key] ??= {max: 0, at: 0, caps: '', framesOver2: 0, framesCoreOver3: 0});
      if (best) {
        if (best.depth > P.max) Object.assign(P, {max: best.depth, at: t, caps: `${best.ca}/${best.cb}`});
        if (best.depth > 0.02) P.framesOver2++;
        if (best.depth > 0.03) worst.push(best);
      }
      if (coreBest > 0.03) P.framesCoreOver3++;
    }
}
const r3 = (x: number) => Math.round(x * 1000) / 1000;
for (const k of Object.keys(perPair)) {
  const P = perPair[k];
  P.max = r3(P.max);
  P.at = r3(P.at);
}
const maxAll = Math.max(0, ...Object.values(perPair).map((p) => p.max));
const coreFrames = Object.values(perPair).reduce((s, p) => s + p.framesCoreOver3, 0);
const pass = maxAll <= 0.06 && coreFrames === 0;
// compact list of the worst windows (merge hits closer than 0.1 s)
worst.sort((x, y) => x.t - y.t);
const windows: {from: number; to: number; pair: string; caps: string; depth: number}[] = [];
for (const h of worst) {
  const w = windows[windows.length - 1];
  const pair = `${h.a}-${h.b}`;
  if (w && w.pair === pair && h.t - w.to < 0.1) {
    w.to = h.t;
    if (h.depth > w.depth) Object.assign(w, {depth: h.depth, caps: `${h.ca}/${h.cb}`});
  } else windows.push({from: h.t, to: h.t, pair, caps: `${h.ca}/${h.cb}`, depth: h.depth});
}
const res = {play: play.id, hz: HZ, pass, maxDepth: r3(maxAll), coreFramesOver3cm: coreFrames, pairs: perPair, windows: windows.map((w) => ({...w, from: r3(w.from), to: r3(w.to), depth: r3(w.depth)}))};
if (args.includes('--json')) console.log(JSON.stringify(res));
else {
  console.log(`${play.id}: ${pass ? 'PASS' : 'FAIL'}  maxDepth ${res.maxDepth} m  core>3cm frames ${coreFrames}`);
  for (const [k, p] of Object.entries(perPair)) console.log(`  ${k}: max ${p.max} @${p.at}s (${p.caps}) frames>2cm ${p.framesOver2} core>3cm ${p.framesCoreOver3}`);
  for (const w of res.windows.slice(0, 12)) console.log(`  ! ${w.pair} ${w.from}-${w.to}s ${w.caps} ${w.depth}`);
}
