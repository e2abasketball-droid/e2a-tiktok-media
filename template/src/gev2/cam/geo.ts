// E2A Graphics Engine V2, cameras: what quality control (tools/gev2/qc) needs to know about every frame of a shot list: where the ball, the bodies
// and the words on the floor are in the picture, how much the camera moves, and when every overlay is on the air. Screen units: 0..1, y down.
import type {V3} from './math.ts';
import {timeAt, viewOf} from './math.ts';
import {aspectOf, camOf} from './previs.ts';
import type {ShotLite} from './previs.ts';
import {BALL_R} from './stage.ts';

type Item = {t0?: number | string; t1?: number | string; clip?: [number, number]; args?: any};
/** cap heights a letter of the condensed display font needs, spacing included (floorLayer.ts label) */
const GLYPH = 0.56;

export const geometryOf = (shots: ShotLite[], fps = 30) => shots.map((x) => {
  const {spec, stage: s} = x, asp = aspectOf(spec), secs = spec.duration ?? 5, n = Math.max(1, Math.round(secs * fps)), any = spec as any;
  const marks = ((s.play as any).marks ?? {}) as Record<string, number>, mark = (m: number | string | undefined, d: number) => (m === undefined ? d : typeof m === 'number' ? m : marks[m] ?? NaN);
  const on = (it: Item, c: number, t: number) => (it.clip ? c >= it.clip[0] && c <= it.clip[1] : t >= mark(it.t0, -1e9) && t <= mark(it.t1, 1e9));
  const clips = Array.from({length: n}, (_, i) => i / fps), plays = clips.map((c) => Math.max(0, Math.min(s.duration, timeAt(spec.time, c))));
  const lists = {floor: (any.floor ?? []) as Item[], fx: (any.fx ?? []) as Item[], labels: (any.labels ?? any.vfx?.labels ?? []) as Item[]};
  const air = Object.fromEntries(Object.entries(lists).map(([k, l]) => [k, l.map((it) => {
    const runs: number[][] = [];
    clips.forEach((c, i) => { if (!on(it, c, plays[i])) return; const r = runs[runs.length - 1]; if (r && r[2] === i - 1) { r[1] = c + 1 / fps; r[2] = i; } else runs.push([c, c + 1 / fps, i]); });
    return {runs: runs.map((r) => [r[0], r[1]]), missing: [it.t0, it.t1].filter((m) => typeof m === 'string' && marks[m] === undefined)};
  })]));
  if (any.still) return {play: (s.play as any).id, seconds: secs, fps, aspect: asp, marks, still: true, air: Object.fromEntries(Object.entries(lists).map(([k, l]) => [k, l.map(() => ({runs: [] as number[][], missing: [] as unknown[]}))])), frames: clips.map((c, i) => ({c: +c.toFixed(4), t: plays[i], move: 0, ball: null, players: {}, words: [] as number[][]}))};
  let last: ReturnType<ReturnType<typeof viewOf>>[] | undefined;
  const frames = clips.map((c, i) => {
    const t = plays[i], k = camOf(x, c), v = viewOf(k, asp), foc = 0.5 / Math.tan((k.fov * Math.PI) / 360);
    const refs = ([[0, 0, 0], [-4, 8, 0], [4, 8, 0], [0, 4, 2]] as V3[]).map(v);
    const move = last ? Math.max(...refs.map((q, j) => (q.d > 0.3 && last![j].d > 0.3 ? Math.hypot((q.x - last![j].x) * asp, q.y - last![j].y) : 0))) : 0;
    last = refs;
    const bp = s.ball(t), b = v(bp), r = (BALL_R * foc) / Math.max(0.2, b.d), turn = Math.atan2(k.target[0] - k.pos[0], k.pos[1] - k.target[1]);
    const players = Object.fromEntries(s.ids.map((id) => { const q = s.points(id, t, 'body').map(v).filter((p) => p.d > 0.2); return [id, q.length ? [Math.min(...q.map((p) => p.x)), Math.min(...q.map((p) => p.y)), Math.max(...q.map((p) => p.x)), Math.max(...q.map((p) => p.y))].map((e) => +e.toFixed(4)) : null]; }));
    const words: any[] = [];
    lists.floor.forEach((it: any, j) => {
      if (it.painter !== 'label' || !on(it, c, t)) return;
      const a = it.args ?? {}, at = typeof a.at === 'string' ? (a.at === 'ball' ? bp : s.body(a.at, t).hips) : a.at ?? [0, 0], size = a.size ?? 0.5, w = (String(a.text ?? '').length * GLYPH * size) / 2;
      // the word lies as floorLayer.ts label() draws it: turned to the camera, or to a fixed yaw
      const yaw = a.yaw === undefined ? turn : (a.yaw * Math.PI) / 180, rx = -Math.cos(yaw), ry = -Math.sin(yaw), ux = Math.sin(yaw), uy = -Math.cos(yaw);
      const X = at[0] + (a.dx ?? 0), Y = at[1] + (a.dy ?? 0), P = (p: number, q: number) => v([X + rx * p + ux * q, Y + ry * p + uy * q, 0]);
      const q = [P(-w, -size / 2), P(w, -size / 2), P(w, size / 2), P(-w, size / 2)], lo = P(0, -size / 2), hi = P(0, size / 2);
      if (q.every((p) => p.d > 0.2)) words.push([j, Math.min(...q.map((p) => p.x)), Math.min(...q.map((p) => p.y)), Math.max(...q.map((p) => p.x)), Math.max(...q.map((p) => p.y)), Math.hypot((hi.x - lo.x) * asp, hi.y - lo.y)].map((e, z) => (z ? +e.toFixed(4) : e)));
    });
    // V3 title placement (tools/gev2/pieces/placement.py): the basket (board, ring, net and the shot clock over it) and every floor painter on the air, as boxes on the screen
    const box = (ps: V3[]) => { const q = ps.map(v).filter((p) => p.d > 0.2); return q.length ? [Math.min(...q.map((p) => p.x)), Math.min(...q.map((p) => p.y)), Math.max(...q.map((p) => p.x)), Math.max(...q.map((p) => p.y))].map((e) => +e.toFixed(4)) : null; };
    const rim = box([[-0.9, 1.2, 2.9], [0.9, 1.2, 2.9], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95], [-0.25, 1.575, 3.05], [0.25, 1.575, 3.05], [0, 1.83, 3.05], [0, 1.32, 3.05], [0, 1.575, 2.6], [-0.45, 1.0, 4.75], [0.45, 1.0, 4.75]]);   // + the shot clock over the board
    const spot = (w: any, tt = t): number[] | null => (typeof w === 'string' ? (s.ids.includes(w) ? s.body(w, tt).hips.slice(0, 2) : w === 'ball' ? bp.slice(0, 2) : null) : Array.isArray(w) && typeof w[0] === 'number' ? w : null);
    const ring = (p: number[] | null, r: number): V3[] => (p ? Array.from({length: 8}, (_, z) => [p[0] + r * Math.cos((z * Math.PI) / 4), p[1] + r * Math.sin((z * Math.PI) / 4), 0] as V3) : []);
    const paint: any[] = [];
    lists.floor.forEach((it: any, j) => {
      if (!on(it, c, t)) return;
      const a = it.args ?? {}, r = a.r ?? 0.55, pts: V3[] = [];
      for (const id of [].concat(a.ids ?? [])) pts.push(...ring(spot(id), 0.6));
      for (const key of ['a', 'b', 'd', 'o', 'id', 'on']) pts.push(...ring(spot(a[key]), r));
      if (Array.isArray(a.at)) for (const q of typeof a.at[0] === 'number' ? [a.at] : a.at) pts.push(...ring(q, it.painter === 'floorWord' ? (String(a.text ?? '').length * GLYPH * (a.size ?? 0.5)) / 2 + 0.2 : r));
      if (it.painter === 'ghostRoute' && typeof a.id === 'string') for (let z = 0; z <= 8; z++) pts.push(...ring(spot(a.id, Math.max(0, Math.min(s.duration, a.from + ((a.to - a.from) * z) / 8))), 0.4));
      if (it.painter === 'room' && typeof a.id === 'string') pts.push(...ring(spot(a.id), a.max ?? 2));
      const b = box(pts); if (b) paint.push([j, it.painter, ...b]);
    });
    return {c: +c.toFixed(4), t: +t.toFixed(4), move: +move.toExponential(2), rim, paint, ball: b.d > 0.2 ? [+b.x.toFixed(4), +b.y.toFixed(4), +r.toFixed(5), s.ballHidden(t, k.pos) ? 1 : 0] : null, players, words};
  });
  return {play: (s.play as any).id, seconds: secs, fps, aspect: asp, marks, air, frames};
});
