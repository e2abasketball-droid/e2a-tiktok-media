// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" EXPERIMENT 3: DECISION TREE IN 3D (pure, no React).
//
// Input: the variants produced by the bbintel branch engine (tools/lab/bbintel/branches.py), i.e. N canonical plays that
// share a byte-identical prefix up to the decision time T (the ball screen) and diverge after it (one per coverage).
// Output: a tree laid on the floor: the trunk = the shared ball path up to T, one branch per variant = the ball's ground
// path from T to the finish, each ending in an outcome label (COVERAGE -> ANSWER, finisher, shot type). The renderer draws
// it as branching floor paths and flies the camera along the chosen branch. All facts come from the play files (ball
// events + sampler); the shared prefix is MEASURED (max position difference), never assumed.
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {V2} from '../vi/analytics.ts';
import {RIM, dist} from '../vi/analytics.ts';

export type Outcome = {coverage: string; answer: string; finisher: string; kind: 'LAYUP' | 'DUNK' | 'JUMPER' | 'THREE'; passes: number;
  tShot: number; at: V2};
export type Branch = {id: string; path: V2[]; outcome: Outcome; label: string; tEnd: number; length: number};
export type Tree = {T: number; prefixDiff: number; trunk: V2[]; root: V2; branches: Branch[]};

const r3 = (x: number) => Math.round(x * 1000) / 1000;

/** first time (30 Hz) at which any player of any variant differs from variant 0 by more than tol metres */
export const divergence = (plays: Play[], tol = 0.01, hz = 30): {t: number; maxBefore: number} => {
  const dur = Math.min(...plays.map((p) => p.duration));
  let maxBefore = 0;
  for (let i = 0; i <= dur * hz; i++) {
    const t = i / hz, f0 = sample(plays[0], t);
    let worst = 0;
    for (const p of plays.slice(1)) {
      const f = sample(p, t);
      for (const id of Object.keys(f0.players)) {
        const a = f0.players[id].pos, b = f.players[id]?.pos ?? a;
        worst = Math.max(worst, Math.hypot(a[0] - b[0], a[1] - b[1]));
      }
    }
    if (worst > tol) return {t: r3(t), maxBefore: r3(maxBefore)};
    maxBefore = Math.max(maxBefore, worst);
  }
  return {t: r3(dur), maxBefore: r3(maxBefore)};
};

/** Ramer-Douglas-Peucker on a polyline (keeps ends) */
export const simplify = (pts: V2[], eps = 0.12): V2[] => {
  if (pts.length < 3) return pts.slice();
  const [a, b] = [pts[0], pts[pts.length - 1]];
  const L = dist(a, b) || 1e-9;
  let iMax = 0, dMax = -1;
  for (let i = 1; i < pts.length - 1; i++) {
    const d = Math.abs((b[0] - a[0]) * (a[1] - pts[i][1]) - (a[0] - pts[i][0]) * (b[1] - a[1])) / L;
    if (d > dMax) { dMax = d; iMax = i; }
  }
  if (dMax <= eps) return [a, b];
  return [...simplify(pts.slice(0, iMax + 1), eps).slice(0, -1), ...simplify(pts.slice(iMax), eps)];
};
export const polyLength = (p: V2[]) => p.slice(1).reduce((s, q, i) => s + dist(p[i], q), 0);
/** point at arc fraction u (0..1) of a polyline + unit tangent */
export const along = (p: V2[], u: number): {at: V2; dir: V2} => {
  const L = polyLength(p), target = Math.max(0, Math.min(1, u)) * L;
  let s = 0;
  for (let i = 1; i < p.length; i++) {
    const d = dist(p[i - 1], p[i]);
    if (s + d >= target - 1e-9 || i === p.length - 1) {
      const k = d > 0 ? Math.min(1, (target - s) / d) : 0;
      return {at: [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k], dir: d > 0 ? [(p[i][0] - p[i - 1][0]) / d, (p[i][1] - p[i - 1][1]) / d] : [0, 1]};
    }
    s += d;
  }
  return {at: p[p.length - 1], dir: [0, 1]};
};

/** the ball's GROUND path (x, y) on [t0, t1] at 30 Hz, simplified */
export const ballGround = (play: Play, t0: number, t1: number, eps = 0.12): V2[] => {
  const pts: V2[] = [];
  for (let t = t0; t <= t1 + 1e-9; t += 1 / 30) { const b = sample(play, Math.min(t, t1)).ball.pos; pts.push([b[0], b[1]]); }
  return simplify(pts, eps);
};

/** the outcome of one variant, read from its ball events and title ("... — drop: X5 drops ... -> pull-up") */
export const outcomeOf = (play: Play, T: number): Outcome => {
  const fin = [...play.ball].reverse().find((e) => e.type === 'shot' || e.type === 'layup') as {type: string; player: string; t0: number; dunk?: boolean} | undefined;
  const passes = play.ball.filter((e) => e.type === 'pass' && e.t0 >= T - 1e-6).length;
  const tShot = fin ? fin.t0 : play.duration;
  const who = fin?.player ?? sample(play, tShot).ball.holder ?? '?';
  const p = sample(play, tShot).players[who]?.pos ?? [0, 0];
  const at: V2 = [p[0], p[1]];
  const kind: Outcome['kind'] = !fin ? 'JUMPER' : fin.type === 'layup' ? (fin.dunk ? 'DUNK' : 'LAYUP') : dist(at, RIM) > 6.6 ? 'THREE' : 'JUMPER';
  const m = /—\s*([a-z]+):.*->\s*(.+)$/i.exec(play.title ?? '');
  const idCov = /-(drop|switch|blitz|hedge|ice|help|under)$/i.exec(play.id)?.[1];
  return {coverage: (m?.[1] ?? idCov ?? play.id).toUpperCase(), answer: (m?.[2] ?? kind).trim().toUpperCase(), finisher: who, kind, passes, tShot: r3(tShot), at};
};

/** the whole tree. `T` defaults to the MEASURED divergence time (and is cross-checked with marks.decision if present). */
export const buildTree = (plays: Play[], T?: number): Tree => {
  if (plays.length < 2) throw new Error('dtree: need at least 2 variants');
  const dv = divergence(plays);
  const Td = T ?? plays[0].marks?.decision ?? dv.t;
  const trunk = ballGround(plays[0], 0, Td);
  const rb = sample(plays[0], Td).ball.pos;
  const branches = plays.map((p) => {
    const o = outcomeOf(p, Td);
    const path = ballGround(p, Td, o.tShot);
    return {id: p.id, path, outcome: o, label: `${o.coverage} → ${o.answer}`, tEnd: o.tShot, length: Math.round(polyLength(path) * 10) / 10};
  });
  return {T: r3(Td), prefixDiff: dv.maxBefore, trunk, root: [rb[0], rb[1]], branches};
};

/** label anchors at the branch ends, pushed apart (>= minSep m) along y so two labels never overlap; pure + deterministic */
export const labelAnchors = (tr: Tree, minSep = 1.35): V2[] => {
  const ends = tr.branches.map((b) => b.path[b.path.length - 1]);
  const out = ends.map((e) => [e[0], e[1] + 0.9] as V2);
  for (let it = 0; it < 30; it++) {
    let moved = false;
    for (let i = 0; i < out.length; i++) for (let j = i + 1; j < out.length; j++) {
      const dx = Math.abs(out[i][0] - out[j][0]), dy = out[i][1] - out[j][1];
      if (dx < 3.4 && Math.abs(dy) < minSep) {
        const push = (minSep - Math.abs(dy)) / 2 + 1e-3, s = dy >= 0 ? 1 : -1;
        out[i][1] += s * push; out[j][1] -= s * push; moved = true;
      }
    }
    if (!moved) break;
  }
  return out.map((p) => [Math.max(-5.6, Math.min(5.6, p[0])), Math.max(1.2, Math.min(10.5, p[1]))] as V2);
};

/** fraction of the chosen branch revealed at play time pt (0 before T, 1 at its shot) */
export const revealAt = (b: Branch, T: number, pt: number) => Math.max(0, Math.min(1, (pt - T) / Math.max(0.1, b.tEnd - T)));
