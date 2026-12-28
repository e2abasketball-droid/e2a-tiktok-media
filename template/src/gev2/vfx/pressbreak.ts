// E2A Graphics Engine V2 · press-break kit (full-court press reel, 26 Dec 2026): pass lines that say whether a pass is on, pressure zones built from
// the drawn bodies, the loaded and the open side of the floor, and the half-court line with the feet and the ball that cross it.
// Every painter measures the DRAWN bodies each frame (c.foot, the baked feet, the baked ball), so a zone grows, shrinks and moves with the play.
// Court frame: x = -7.5..7.5 (sidelines), y = 0 (baseline of the attacked basket) .. 28; the half-court line is y = 14 and belongs to the backcourt (FIBA Art. 2.3).
// Guide: docs/graphics-engine-v2/kit/PRESSBREAK.md
import type {FloorCtx} from '../floorLayer';
import {registerPainter} from '../floorLayer';
import type {V2} from './geom';
import {centre, clamp, dist, easeOut, hull, lerp2, passWindow, smooth, speedAt, team, TIMING} from './geom';
import {arc, beam, blend, edges, head, pool, wash} from './light';
import {LINES, NOW} from './lines';

type G = CanvasRenderingContext2D;
/** open = green (brief 26 Dec: green or blue = open); blocked and trap = the palette red */
export const OPEN = '#3DDC84';
const HALF = 14, SIDE = 7.5, END = 28;
const pt = (c: FloorCtx, v: any): V2 => (Array.isArray(v) ? (v as V2) : v === 'ball' ? (c.ball().slice(0, 2) as V2) : c.foot(v));
const defenders = (c: FloorCtx) => Object.keys(c.anim.players).filter((i) => team(i) === 'X').map((id) => ({id, p: c.foot(id), v: speedAt(c.anim, id, c.t)}));
const ang = (a: V2, b: V2) => Math.atan2(b[1] - a[1], b[0] - a[0]);
const along = (a: V2, b: V2, s: number): V2 => { const L = dist(a, b) || 1; return [a[0] + ((b[0] - a[0]) * s) / L, a[1] + ((b[1] - a[1]) * s) / L]; };
const mix = (p: number, q: number, u: number) => p + (q - p) * u;
const inCourt = (p: V2): V2 => [clamp(p[0], -SIDE, SIDE), clamp(p[1], 0, END)];

/** both feet of a drawn body at the play second: [left, right], each {p, down} (down = how firmly it stands, 0..1) */
export const feetAt = (c: FloorCtx, id: string, t = c.t): {p: V2; down: number}[] => {
  const a = c.anim, f = a.players[id].feet, x = clamp(t * a.fps, 0, a.n - 1), i = Math.min(Math.floor(x), a.n - 2), u = x - i;
  const at = (k: number) => f[i * 8 + k] + (f[(i + 1) * 8 + k] - f[i * 8 + k]) * u;
  return [0, 4].map((o) => ({p: [at(o), at(o + 1)] as V2, down: clamp(at(o + 3))}));
};

/** a straight pass line with its state: the width and dash of lines.ts (a pass is the only dashed line) */
const line = (g: G, c: FloorCtx, p: V2, q: V2, u: number, color: string, o: {dash?: boolean; w?: number; a?: number}) => {
  const L = dist(p, q), s0 = Math.min(0.55, L * 0.2), s1 = Math.max(s0 + 0.2, L * u - 0.45);
  if (s1 <= s0 + 0.05) return;
  const A = along(p, q, s0), B = along(p, q, s1), w = (o.w ?? LINES.pass.w) * NOW.p.weight;
  beam(g, edges([A, B], false), {color, w, a: o.a ?? 1, glow: LINES.pass.glow, dash: o.dash ? LINES.pass.dash : undefined, off: o.dash ? -c.clip * 1.4 : undefined, fade: {a: A, b: B, lo: 0.45}}, c.ink);
  head(g, along(p, q, s1 + w * 4.2), ang(p, q), w * 4.6, {color, a: o.a ?? 1}, c.ink);
};

/** {a, b, state?: 'open' | 'blocked' | 'future' | 'done' | 'auto', from?, to?, style?}: a pass line that says whether the pass is on.
 *  open = green whole line; blocked = red line that stops at the defender who closes it, with a bar; future = green dashed (it may come);
 *  done = solid gold, drawn with the ball between marks `from` and `to` (play seconds or mark names); auto = open or blocked, measured every
 *  frame from the free corridor of the pass (passWindow: distance of every defender, his arms, the ground he covers) */
registerPainter('passLine', (g, c, a) => {
  if (Array.isArray(a.to)) { (a.to as string[]).forEach((b, i) => pass(g, {...c, since: c.since - i * (a.step ?? 0.16)} as FloorCtx, {...a, b})); return; }
  pass(g, c, a);
});
const pass = (g: G, c: FloorCtx, a: any) => {
  const p = pt(c, a.a), q = pt(c, a.b), on = easeOut(c.since / (a.draw ?? TIMING.draw));
  let state: string = a.state ?? 'auto';
  const w = state === 'auto' || state === 'blocked' ? passWindow(p, q, a.style ?? 'chest', defenders(c)) : null;
  if (state === 'auto') state = w!.min < (a.limit ?? 0.15) ? 'blocked' : 'open';
  if (state === 'done') {
    const t0 = c.mark(a.from), t1 = c.mark(a.to), u = clamp((c.t - t0) / Math.max(0.05, t1 - t0));
    if (u > 0) line(g, c, p, q, u, a.color ?? c.pal.attack, {w: LINES.run.w});
    return;
  }
  if (state === 'blocked') {
    const s = clamp(w!.at, 0.15, 0.9), m = lerp2(p, q, s), L = dist(p, q), stop = Math.max(0.9, L * s - 0.25);
    line(g, c, p, along(p, q, stop + 0.45), on, c.pal.error, {a: 0.95});
    if (on > 0.9) {
      const k = easeOut((c.since - (a.draw ?? TIMING.draw)) / 0.25), th = ang(p, q) + Math.PI / 2, r = 0.55 * k;
      beam(g, edges([[m[0] + Math.cos(th) * r, m[1] + Math.sin(th) * r], [m[0] - Math.cos(th) * r, m[1] - Math.sin(th) * r]], false), {color: c.pal.error, w: 0.11, glow: 0.6}, c.ink);
      pool(g, m[0], m[1], 0.7, c.pal.error, 0.35 * k);
    }
    return;
  }
  line(g, c, p, q, on, a.color ?? OPEN, {dash: state === 'future', a: state === 'future' ? 0.9 : 1});
  if (state === 'open' && on > 0.95 && a.ring !== false) { const [x, y] = q; beam(g, arc(x, y, 0.62), {color: a.color ?? OPEN, w: 0.06, glow: 0.6}, c.ink); pool(g, x, y, 0.9, a.color ?? OPEN, 0.3); }
};

/** {id, from, to}: the pivot. The foot that stays on the floor between marks `from` and `to` (measured from the baked feet: the one that moves least) gets a
 *  gold disc that does not move; the free foot leaves a white arc round it. If the planted foot slides more than 0.12 m the disc turns red: a travel */
registerPainter('pivotFoot', (g, c, a) => {
  const t0 = c.mark(a.from), t1 = c.mark(a.to), A = feetAt(c, a.id, t0), B = feetAt(c, a.id, t1), k = A.map((f, i) => dist(f.p, B[i].p)), i = k[0] <= k[1] ? 0 : 1, j = 1 - i;
  const on = easeOut(c.since / 0.35), now = feetAt(c, a.id), P = A[i].p, slide = dist(now[i].p, P), color = slide > (a.limit ?? 0.12) ? c.pal.error : c.pal.attack;
  pool(g, P[0], P[1], 0.45, color, 0.55 * on);
  beam(g, arc(P[0], P[1], 0.2), {color, w: 0.07, glow: 0.8, a: on}, c.ink);
  if (c.t > t0) {
    const tr: V2[] = [];
    for (let s = t0; s <= Math.min(c.t, t1) + 1e-6; s += 1 / 30) tr.push(feetAt(c, a.id, s)[j].p);
    if (tr.length > 1) beam(g, edges(tr, false), {color: '#FFFFFF', w: 0.045, a: 0.85 * on, glow: 0.4, fade: {a: tr[0], b: tr[tr.length - 1], lo: 0.2}}, c.ink);
    const e = tr[tr.length - 1];
    beam(g, arc(e[0], e[1], 0.14), {color: '#FFFFFF', w: 0.04, a: on}, c.ink);
  }
});

/** the part of a boundary line that works as a defender: the sideline and the half-court line beside the ball, as long as it is near */
const walls = (b: V2, reach: number): {a: V2; b: V2; d: number}[] => {
  const out: {a: V2; b: V2; d: number}[] = [], sx = Math.sign(b[0]) || 1, ds = SIDE - Math.abs(b[0]), dh = Math.abs(b[1] - HALF);
  if (ds < reach) out.push({a: [sx * SIDE, clamp(b[1] - 2.6, HALF - 0.2, END)], b: [sx * SIDE, clamp(b[1] + 2.6, 0, END)], d: ds});
  if (dh < reach && b[1] >= HALF - 0.3) out.push({a: [clamp(b[0] - 3.2 * sx, -SIDE, SIDE), HALF], b: [sx * SIDE, HALF], d: dh});
  return out;
};

/** {ball: id, d: [ids], walls?: true, color?}: the trap, from the real feet: the handler, the defenders closing on him, and the sideline and half-court
 *  line when they are near (at a sideline near half court they work as two more defenders). The red area is the hull of those points, inside the court;
 *  `walls` lights the boundary lines that take part */
registerPainter('pressureZone', (g, c, a) => {
  const b = pt(c, a.ball), D = (a.d as string[]).map((id) => c.foot(id)), on = easeOut(c.since / 0.45), color = a.color ?? c.pal.error;
  const pts: V2[] = [b, ...D.map((d) => along(b, d, dist(b, d) + 0.55))];
  const W = a.walls === false ? [] : walls(b, a.reach ?? 3.2);
  for (const w of W) pts.push(w.a, w.b);
  const H = hull(pts.map(inCourt)), m = centre(H), Hs = H.map((p) => lerp2(m, p, 0.78 + 0.22 * on));
  wash(g, edges(Hs), color, m, Hs[0], 0.1, 0.34 * on * (0.9 + 0.1 * Math.sin(c.clip * 5)), c.ink);
  beam(g, edges(Hs), {color, w: 0.045, a: 0.85 * on, glow: 0.4}, c.ink);
  W.forEach((w, i) => { const k = easeOut((c.since - 0.25 - i * 0.18) / 0.35); if (k > 0) beam(g, edges([w.a, lerp2(w.a, w.b, k)], false), {color, w: 0.16, glow: 0.9}, c.ink); });
});

/** {id | at, r?, color?}: open space around a receiver (or a point): green light and a ring that breathes */
registerPainter('openSpace', (g, c, a) => {
  const [x, y] = pt(c, a.id ?? a.at), on = easeOut(c.since / 0.4), r = (a.r ?? 1.6) * (0.85 + 0.15 * on), color = a.color ?? OPEN;
  pool(g, x, y, r * 1.25, color, 0.42 * on);
  beam(g, arc(x, y, r * (1 + 0.04 * Math.sin(c.clip * 4))), {color, w: 0.05, a: 0.9 * on, glow: 0.6, dash: [0.5, 0.3], off: -c.clip * 0.8}, c.ink);
});

/** {ball?: id, y0?, y1?, split?}: the loaded and the open side, counted every frame from the real defenders between y0 and y1: the side with more of them is
 *  red, the other green. split = x of the dividing line (default 0, the middle of the floor) */
registerPainter('sideLoad', (g, c, a) => {
  const y0 = a.y0 ?? HALF, y1 = a.y1 ?? END, x0 = a.split ?? 0, X = defenders(c).filter((d) => d.p[1] > y0 - 1 && d.p[1] < y1 + 1);
  const left = X.filter((d) => d.p[0] < x0).length, right = X.length - left, on = easeOut(c.since / 0.45);
  if (left === right) return;
  const load = left > right ? -1 : 1;
  for (const s of [-1, 1]) {
    const color = s === load ? c.pal.error : OPEN, xa = x0, xb = mix(x0, s * SIDE, on), hi = s === load ? 0.26 : 0.3;
    wash(g, edges([[xa, y0], [xb, y0], [xb, y1], [xa, y1]]), color, [xa, (y0 + y1) / 2], [s * SIDE, (y0 + y1) / 2], 0.04, hi, c.ink);
  }
  beam(g, edges([[x0, y0], [x0, mix(y0, y1, on)]], false), {color: '#FFFFFF', w: 0.03, a: 0.6}, c.ink);
});

/** {id, color?}: the half-court line and what crosses it. The line lights up; both feet of the dribbler and the ball get a dot: white while in the backcourt
 *  (the line itself is backcourt), green once past it. When all three are past, the line turns green (FIBA 28.1.2: ball and both feet in the frontcourt).
 *  `back: mark` = from that second a ball that goes back over the line turns the line red (FIBA 30: illegal return) */
registerPainter('halfLine', (g, c, a) => {
  const on = easeOut(c.since / 0.4), F = feetAt(c, a.id), bl = c.ball(), b: V2 = [bl[0], bl[1]], over = (p: V2) => p[1] < HALF - 0.025;
  const all = F.every((f) => over(f.p)) && over(b), bad = a.back !== undefined && c.t >= c.mark(a.back) && !over(b);
  const color = bad ? c.pal.error : all ? OPEN : '#FFFFFF', k = smooth(0, 0.25, c.since);
  beam(g, edges([[-SIDE * on, HALF], [SIDE * on, HALF]], false), {color, w: 0.09, glow: 0.9, a: 0.95}, c.ink);
  if (a.dots === false) return;
  F.forEach((f) => { const g2 = over(f.p) ? OPEN : '#FFFFFF'; pool(g, f.p[0], f.p[1], 0.3, g2, 0.55 * k); beam(g, arc(f.p[0], f.p[1], 0.17), {color: g2, w: 0.04, a: k}, c.ink); });
  const bc = bad ? c.pal.error : over(b) ? OPEN : blend('#FFFFFF', c.pal.attack, 0.5);
  pool(g, b[0], b[1], 0.42, bc, 0.6 * k);
  beam(g, arc(b[0], b[1], 0.24), {color: bc, w: 0.05, a: k}, c.ink);
});
