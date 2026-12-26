// E2A Graphics Engine V2, tactical effects drawn on the floor. Every painter reads the DRAWN bodies (c.foot) and measures it takes itself, so
// a graphic opens, closes and moves with the play. Colours come from the palette: attack = gold, defence and space = ice / white, error = red
// (only for a defensive error). Names, purpose and arguments of every effect: vfx/catalogue.ts and docs/graphics-engine-v2/VFX.md.
import {holderAt} from '../anim';
import type {FloorCtx, Palette} from '../floorLayer';
import {registerPainter} from '../floorLayer';
import type {V2} from './geom';
import {area, bow, centre, clamp, contest, cut, dist, easeLock, easeOut, groundPath, HOOP, hull, lengthOf, lerp2, mix, pairs, passWindow, smooth, speedAt, team, TIMING, toLine} from './geom';
import {arc, badge, beam, blend, blob, broken, edges, floorFigure, floorText, head, poly, pool, tint, wash} from './light';
import {figureAt, freeSide, LIMIT, LINES, NOW, twoMen} from './lines';
import {quietSpot, wordSpots} from './place';

type G = CanvasRenderingContext2D;
export type Role = keyof Palette;
const D = TIMING.draw;
const pt = (c: FloorCtx, v: any): V2 => (Array.isArray(v) ? (v as V2) : v === 'rim' ? HOOP : v === 'ball' ? (c.ball().slice(0, 2) as V2) : c.foot(v));
const col = (c: FloorCtx, a: any, r: Role): string => a.color ?? c.pal[(a.role ?? r) as Role];
const others = (c: FloorCtx, side: 'O' | 'X') => Object.keys(c.anim.players).filter((i) => team(i) === side).map((id) => ({id, p: c.foot(id), v: speedAt(c.anim, id, c.t)}));
const ang = (a: V2, b: V2) => Math.atan2(b[1] - a[1], b[0] - a[0]);
/** toward the lower edge of the picture on the floor (yaw 0 = camera behind half court) */
const down = (c: FloorCtx): V2 => { const r = (c.yaw * Math.PI) / 180; return [-Math.sin(r), Math.cos(r)]; };
const right = (c: FloorCtx): V2 => { const d = down(c); return [-d[1], d[0]]; };
/** smallest cap height in metres at a floor point: the px of the profile (`c.cap` gives 34 px); never more than 1.1 m, a low camera would fill the court with it */
const least = (c: FloorCtx, m: V2) => Math.min(1.1, (c.cap(m) * NOW.p.px) / 34);
/** a word or a number on the wood, size = cap height in metres, on screen never under the px of the profile */
const floorWord = (g: CanvasRenderingContext2D, c: FloorCtx, text: string, x: number, y: number, size: number, color: string, yaw: number, ink: number, align?: CanvasTextAlign) => floorText(g, text, x, y, Math.max(size, least(c, [x, y])), color, yaw, ink, align);
/** a measured figure on the wood with its unit: 7.3 m, 0.4 s */
const figure = (g: CanvasRenderingContext2D, c: FloorCtx, v: number, unit: string, m: V2, size: number) => floorFigure(g, v.toFixed(1), unit, m[0], m[1], Math.max(size, least(c, m)), c.pal.ink, c.yaw, c.ink);
const add = (p: V2, d: V2, k: number): V2 => [p[0] + d[0] * k, p[1] + d[1] * k];
/** line with an arrow at the moving end; returns the end */
const run = (g: G, c: FloorCtx, pts: V2[], p: number, o: {color: string; w: number; a?: number; lo?: number; dash?: number[]; arrow?: boolean; off?: number; glow?: number; from?: number}) => {
  const L = lengthOf(pts), s1 = L * clamp(p), hs = o.arrow === false ? 0 : o.w * 4.6;
  const q = cut(pts, o.from ?? 0, Math.max(0.02, s1 - hs * 0.7));
  if (q.length < 2 || s1 < 0.12) return pts[0];
  const e = cut(pts, 0, s1), end = e[e.length - 1], back = cut(pts, Math.max(0, s1 - Math.max(0.3, hs)), s1)[0];
  beam(g, poly(q), {color: o.color, w: o.w, a: o.a, dash: o.dash, off: o.off, glow: o.glow, fade: {a: q[0], b: end, lo: o.lo ?? 0.25}}, c.ink);
  if (hs && s1 > hs) head(g, end, ang(back, end), hs, {color: o.color, a: (o.a ?? 1) * smooth(hs, hs * 2.2, s1)}, c.ink);
  // while it is being drawn the tip is the brightest point
  if (p < 1 && c.ink < 0.5) pool(g, end[0], end[1], 0.34, blend(o.color, '#FFFFFF', 0.6), 0.55 * (o.a ?? 1) * Math.sin(Math.PI * clamp(p)));
  return end;
};

/** a whole line (already run) or the only dashed one (a pass): widths, dash and light from the table in lines.ts; k = lighter or heavier than usual */
const way = (g: G, c: FloorCtx, kind: 'run' | 'pass', pts: V2[], p: number, o: {color: string; k?: number; a?: number; lo?: number; arrow?: boolean}) => { const S = LINES[kind]; return run(g, c, pts, p, {color: o.color, w: S.w * (o.k ?? 1), a: (o.a ?? 1) * S.a, lo: o.lo ?? (kind === 'pass' ? 0.75 : 0.3), dash: S.dash, glow: S.glow, arrow: o.arrow ?? S.end === 'arrow'}); };
/** what is still to come: a hollow track, two thin edges and an open head; the whole line of what has been run fills it */
const hollow = (g: G, c: FloorCtx, pts: V2[], p: number, o: {color: string; k?: number; a?: number}) => {
  const S = LINES.future, L = lengthOf(pts), s1 = L * clamp(p), w = LINES.run.w * (o.k ?? 1) * NOW.p.weight * 1.3 * 0.95, hs = w * 3.6;
  if (s1 < 0.3) return;
  const q = cut(pts, 0, Math.max(0.05, s1 - hs * 0.72)), e = cut(pts, 0, s1), end = e[e.length - 1], dir = ang(cut(pts, Math.max(0, s1 - 0.35), s1)[0], end), A = (o.a ?? 1) * S.a, cs = Math.cos(dir), sn = Math.sin(dir);
  const N = q.map((_, i): V2 => { const a = q[Math.max(0, i - 1)], b = q[Math.min(q.length - 1, i + 1)], l = dist(a, b) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }), H = (u: number, v: number): V2 => [end[0] + (cs * u - sn * v) * hs, end[1] + (sn * u + cs * v) * hs];
  const lt = q.map((v, i) => add(v, N[i], w)), rt = q.map((v, i) => add(v, N[i], -w));
  g.save();
  g.lineJoin = 'round';
  g.lineCap = 'butt';
  g.setLineDash([]);
  if (c.ink < 0.5) { g.strokeStyle = tint('#000000', 0.2 * A); g.lineWidth = w * 3; g.stroke(poly(q)); }
  g.strokeStyle = tint(o.color, 0.2 * A);
  g.lineWidth = w * 2;
  g.stroke(poly(q));
  g.restore();
  for (const l of [lt, rt]) beam(g, poly(l), {color: o.color, w: S.w, a: A, glow: 0, under: 0.5, cap: 'butt'}, c.ink);
  beam(g, edges([lt[lt.length - 1], H(-0.72, 0.62), H(0, 0), H(-0.72, -0.62), rt[rt.length - 1]], false), {color: o.color, w: S.w, a: A, glow: 0, under: 0.5}, c.ink);
};
/** the way of a player between two play seconds, as a coach may believe it: whole and filled up to his toes, hollow from there to where he is going */
const track = (g: G, c: FloorCtx, id: string, t0: number, t1: number, o: {color: string; k?: number; draw?: number; ahead?: boolean; tail?: number}) => {
  const now = clamp(c.t, t0, t1), all = groundPath(c.anim, id, t0, t1), past = now - t0 > 0.02 ? lengthOf(groundPath(c.anim, id, t0, now)) : 0, L = lengthOf(all), toe = Math.min(L, past + (now < t1 ? LIMIT.toe : 0));
  if (L < 0.25) return;
  if (o.ahead !== false && L - toe > 0.3) hollow(g, c, cut(all, toe, L), easeOut(c.since / (o.draw ?? 0.45)), o);
  if (toe > 0.3) way(g, c, 'run', cut(all, o.tail ? Math.max(0, past - o.tail) : 0, toe), 1, {color: o.color, k: o.k, lo: 0.15});
};
/** ONE distance: a thin rule from ring to ring with a cap at each end, the figure in its middle; near each other it moves beside the two bodies, like the measure on a plan, so it never disappears */
const rule = (g: G, c: FloorCtx, p: V2, q: V2, on: number, o: {color: string; size?: number; number?: boolean; side?: number; k?: number; a?: number; ids?: [string, string]}) => {
  const S = LINES.distance, L = dist(p, q), A = g.globalAlpha;
  if (L < 0.35) return;
  const u: V2 = [(q[0] - p[0]) / L, (q[1] - p[1]) / L], n: V2 = [-u[1], u[0]], dn = down(c), rt = right(c), side = o.side ?? freeSide(p, q, rt, dn), d: V2 = [dn[0] * 0.8 + rt[0] * 0.6 * side, dn[1] * 0.8 + rt[1] * 0.6 * side], sg = n[0] * d[0] + n[1] * d[1] >= 0 ? 1 : -1;
  // too near for a rule between the rings: it slides out to the side of the camera and measures from hips to hips
  const near = smooth(2.5, 1.9, L), sh = near * 0.8 * sg, r = mix(LIMIT.ring, 0, near), size = Math.max(o.size ?? 0.5, least(c, lerp2(p, q, 0.5))), P = add(p, n, sh), Q = add(q, n, sh);
  const f = figureAt(P, Q, size * 1.06, size * 0.5, rt, dn, side), show = o.number !== false, a = add(P, u, r), b = add(Q, u, -r), M = show && f.inside ? f.at : lerp2(P, Q, 0.5), w = S.w * (o.k ?? 1), look = {color: o.color, w, a: (o.a ?? 1) * S.a, glow: S.glow, under: 0.9, cap: 'butt' as CanvasLineCap};
  const seg = (x: V2, y: V2) => { if (dist(x, y) > 0.05) beam(g, edges([x, y], false), look, c.ink); };
  const ha = dist(M, a), hb = dist(M, b);
  if (show && f.inside) { seg(a, add(M, u, -Math.max(f.gap, ha * (1 - on)))); seg(add(M, u, Math.max(f.gap, hb * (1 - on))), b); } else seg(add(M, u, -ha * on), add(M, u, hb * on));
  for (const e of [a, b]) beam(g, edges([add(e, n, LIMIT.cap * on), add(e, n, -LIMIT.cap * on)], false), {...look, w: w * 1.5}, c.ink);
  if (near > 0.02) for (const [x, y] of [[p, P], [q, Q]] as [V2, V2][]) beam(g, edges([add(x, n, sg * 0.3), y], false), {...look, w: w * 0.6, a: look.a * 0.5 * near}, c.ink);
  if (show) {
    g.globalAlpha = A * clamp(on * 1.5 - 0.5);
    figure(g, c, L, 'm', f.inside ? f.at : add(f.at, n, 0), size);
    if (o.ids) { const m = add(f.at, dn, size * 1.12); floorWord(g, c, `${NOW.num(o.ids[0])} TO ${NOW.num(o.ids[1])}`, m[0], m[1], size * 0.5, o.color, c.yaw, c.ink); }
    g.globalAlpha = A;
  }
};

// ---------------------------------------------------------------- who: rings under the bodies
/** who is who, readable without colour as well: attack = closed ring, defence = open ring; the heavier the ring, the more he matters. One ring per player, it does not turn and does not pulse */
type RingState = {role: Role; arcs: number; gap: number; w: number; pool: number; r: number; a: number};
export const RING: Record<string, RingState> = {
  handler: {role: 'attack', arcs: 1, gap: 0, w: 0.072, pool: 0.34, r: 1, a: 1},
  open: {role: 'attack', arcs: 1, gap: 0, w: 0.072, pool: 0.62, r: 1.06, a: 1},
  attacker: {role: 'attack', arcs: 1, gap: 0, w: 0.036, pool: 0.12, r: 0.92, a: 0.8},
  helper: {role: 'defence', arcs: 2, gap: 0.36, w: 0.076, pool: 0.3, r: 1.04, a: 1},
  defender: {role: 'defence', arcs: 2, gap: 0.42, w: 0.044, pool: 0.12, r: 0.94, a: 0.85},
  beaten: {role: 'defence', arcs: 2, gap: 0.68, w: 0.04, pool: 0.04, r: 0.9, a: 0.6},
  error: {role: 'error', arcs: 1, gap: 0, w: 0.066, pool: 0.4, r: 1, a: 1},
};
const mark = (g: G, c: FloorCtx, id: string, state: string, on = 1, o: {r?: number; color?: string; a?: number} = {}) => {
  const S = RING[state] ?? RING.attacker, [x, y] = c.foot(id), color = o.color ?? c.pal[S.role], r = (o.r ?? 0.54) * S.r * mix(1.14, 1, easeOut(on)), A = g.globalAlpha;
  g.globalAlpha = A * S.a * (o.a ?? 1) * clamp(on * 1.6);
  pool(g, x, y, r * 1.5, color, S.pool * NOW.p.pool * (1 - 0.5 * c.ink));
  // the ring of the defence is open to the left and right of the picture: its two arcs stand in front of and behind the feet, whatever the camera
  const step = Math.PI * (1 - S.gap), sp = ang([0, 0], down(c)) - step / 2;
  beam(g, S.arcs === 1 ? arc(x, y, r, 0, Math.PI * 2 * clamp(on)) : broken(x, y, r, S.arcs, S.gap, sp, on), {color, w: S.w, glow: 0.8, cap: S.arcs > 1 ? 'round' : 'butt'}, c.ink);
  g.globalAlpha = A;
};
/** the man with the ball: a help is only understood when the threat is seen first. `ball: false` leaves him out */
const threat = (c: FloorCtx, a: any, t0?: number): string | null => { const h = a.ball === false ? null : a.ball ?? holderAt(c.anim, t0 === undefined ? c.t : Math.min(c.t, t0)); return h && h !== a.man && h !== a.d && team(h) !== team(a.d) ? h : null; };
/** {ids | id, state?, r?} */
registerPainter('playerRing', (g, c, a) => { for (const id of (a.ids ?? [a.id]) as string[]) mark(g, c, id, a.state ?? (team(id) === 'X' ? 'defender' : 'attacker'), clamp(c.since / 0.4), a); });

// ---------------------------------------------------------------- where: routes
/** {id, from, to, tail?}: written on the floor by the body itself, whole, up to his toes and not further; tail = metres that stay visible behind him */
registerPainter('bodyRoute', (g, c, a) => { const t0 = c.mark(a.from), t1 = c.mark(a.to); if (c.t > t0 + 0.05) track(g, c, a.id, t0, t1, {color: col(c, a, team(a.id) === 'X' ? 'defence' : 'attack'), ahead: false, tail: a.tail, k: a.k ?? 0.8}); });
/** {id, from, to}: what comes next, hollow; the whole line fills it while he runs */
registerPainter('ghostRoute', (g, c, a) => {
  const t0 = c.mark(a.from), t1 = c.mark(a.to), color = col(c, a, team(a.id) === 'X' ? 'defence' : 'attack');
  if (t1 - t0 < 0.1) return;
  track(g, c, a.id, t0, t1, {color, draw: a.draw ?? 0.5, k: a.k});
});

// ---------------------------------------------------------------- windows and lanes: width = what is really free
/** {a, b, style?, step?, actual?}: free corridor of the pass, measured every frame: distance of a defender - his arms at ball height - the ground he covers */
registerPainter('passWindow', (g, c, a) => {
  let p = pt(c, a.a); const q = pt(c, a.b), L0 = dist(p, q) || 1, n0: V2 = [-(q[1] - p[1]) / L0, (q[0] - p[0]) / L0];
  if (a.step) p = add(p, n0, a.step);
  const w = passWindow(p, q, a.style ?? 'chest', others(c, 'X')), L = dist(p, q) || 1, n: V2 = [-(q[1] - p[1]) / L, (q[0] - p[0]) / L], N = w.left.length - 1;
  const on = easeOut(c.since / D), color = col(c, a, a.actual ? 'attack' : 'space'), open = a.hold ? 1 : smooth(-0.12, 0.12, w.min), s0 = 0.55 / L, s1 = 1 - 0.5 / L;
  const lt: V2[] = [], rt: V2[] = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    if (u < s0 || u > mix(s0, s1, on)) continue;
    const m = lerp2(p, q, u), taper = 0.35 + 0.65 * smooth(s0, s0 + 0.3, u), f = (x: number) => Math.max(0.05, Math.min(x, 0.62) * taper);
    lt.push(add(m, n, f(w.left[i])));
    rt.push(add(m, n, -f(w.right[i])));
  }
  if (lt.length < 3) return;
  const A = g.globalAlpha;
  g.globalAlpha = A * (0.35 + 0.65 * open);
  wash(g, edges([...lt, ...rt.reverse()]), color, p, q, 0.1, 0.4 * (0.4 + 0.6 * open), c.ink);
  rt.reverse();
  for (const e of [lt, rt]) beam(g, poly(e), {color, w: 0.03, a: 0.9, glow: 0.7, under: 0.7, fade: {a: e[0], b: e[e.length - 1], lo: 0.3}}, c.ink);
  const e = lerp2(p, q, mix(s0, s1, on));
  way(g, c, 'pass', [lerp2(p, q, s0), e], 1, {color: c.pal.attack, k: 0.5, a: 0.85, arrow: false});
  g.globalAlpha = A;
  // the narrowest place, while it matters
  if (w.who && w.min < 0.35 && on > 0.95 && a.pinch !== false) { const m = lerp2(p, q, w.at), i = Math.round(w.at * N); beam(g, edges([add(m, n, Math.max(0.12, Math.min(0.62, w.left[i]))), add(m, n, -Math.max(0.12, Math.min(0.62, w.right[i])))], false), {color: c.pal.defence, w: 0.03, a: 0.8}, c.ink); }
});
/** {id, to?}: runway from the player to the rim, as wide as the nearest defenders leave it, with chevrons that run to the rim */
registerPainter('laneReveal', (g, c, a) => {
  const p = pt(c, a.id), q = pt(c, a.to ?? 'rim'), L = dist(p, q) || 1, n: V2 = [-(q[1] - p[1]) / L, (q[0] - p[0]) / L], dir = ang(p, q), X = others(c, 'X'), on = easeOut(c.since / D), color = col(c, a, 'attack');
  const half = (u: number, s: number) => { const m = lerp2(p, q, u); let f = 0.85; for (const d of X) { const lat = ((d.p[0] - m[0]) * n[0] + (d.p[1] - m[1]) * n[1]) * s, al = Math.abs((d.p[0] - m[0]) * -n[1] + (d.p[1] - m[1]) * n[0]); if (lat > -0.2 && al < 0.7) f = Math.min(f, Math.hypot(Math.max(0, lat), al) - 0.4); } return Math.max(0.12, f); };
  const N = 26, lt: V2[] = [], rt: V2[] = [], s0 = Math.min(0.4, 0.5 / L), s1 = Math.max(s0 + 0.1, 1 - 0.3 / L), U: number[] = [];
  let hl = Array.from({length: N + 1}, (_, i) => half(i / N, 1)), hr = Array.from({length: N + 1}, (_, i) => half(i / N, -1));
  const soft = (h: number[]) => h.map((_, i) => Math.min(h[i], (h[Math.max(0, i - 1)] + h[i] + h[Math.min(N, i + 1)]) / 3));
  for (let k = 0; k < 3; k++) { hl = soft(hl); hr = soft(hr); }
  for (let i = 0; i <= N; i++) { const u = i / N; if (u < s0 || u > mix(s0, s1, on)) continue; const m = lerp2(p, q, u); lt.push(add(m, n, hl[i])); rt.push(add(m, n, -hr[i])); U.push(i); }
  if (lt.length < 3) return;
  wash(g, edges([...lt, ...[...rt].reverse()]), color, p, q, 0.12, 0.4, c.ink);
  for (const e of [lt, rt]) beam(g, poly(e), {color, w: 0.03, a: 0.85, under: 0.6, fade: {a: e[0], b: e[e.length - 1], lo: 0.35}}, c.ink);
  for (let k = 0; k < 5; k++) {
    const u = s0 + (s1 - s0) * ((k / 5 + c.clip * 0.38) % 1), i = Math.round(u * N);
    if (u > mix(s0, s1, on) - 0.04) continue;
    const m = lerp2(p, q, u), h = Math.min(hl[i], hr[i], 0.6) * 0.62, bk = 0.24, cs = Math.cos(dir), sn = Math.sin(dir);
    beam(g, edges([[m[0] - cs * bk + n[0] * h, m[1] - sn * bk + n[1] * h], m, [m[0] - cs * bk - n[0] * h, m[1] - sn * bk - n[1] * h]], false), {color, w: 0.034, a: 0.8 * Math.sin(Math.PI * clamp((u - s0) / (s1 - s0))) ** 0.7, glow: 0.6, under: 0.5}, c.ink);
  }
});

// ---------------------------------------------------------------- contact, help, rotation
/** {screener, defender, at, t, held?}: the sign of every coach's board: ONE short bar across the way of the defender, where the two bodies touch. It locks in at the contact, stands still and goes
 *  when he is free; nothing spreads over the floor */
registerPainter('screenImpact', (g, c, a) => {
  const t = c.mark(a.t), s = c.foot(a.screener), d = c.foot(a.defender), S = LINES.screen, color = col(c, a, 'attack'), age = a.clock === 'clip' ? c.since - (a.delay ?? 0) : c.t - t;
  if (age < 0) return;
  // the place of the hit, not the place of the bodies: the mark does not wander with them
  const at = (id: string): V2 => c.foot(id, t - c.t), p = at(a.screener), q = at(a.defender), m = a.at ? (a.at as V2) : lerp2(p, q, 0.5), th = ang(p, q), hit = easeLock(age / 0.2), w = LIMIT.screen * hit, nx = -Math.sin(th), ny = Math.cos(th);
  const A = g.globalAlpha, hold = a.held ? 1 - smooth(a.held, a.held + 0.35, age) : 1;
  g.globalAlpha = A * hold * (1 - smooth(0.15, 0.7, dist(s, d) - 1.1));
  beam(g, edges([[m[0] + nx * w, m[1] + ny * w], [m[0] - nx * w, m[1] - ny * w]], false), {color, w: S.w, glow: S.glow, under: 1, cap: 'butt'}, c.ink);
  g.globalAlpha = A;
});
/** {d, man, t0, ball?: the man with the ball}: first the threat (his ring), then the answer: the ring of the helper and the way he has come, last the man he leaves, tied to him by a thin rule */
registerPainter('helpCommit', (g, c, a) => {
  const ball = threat(c, a, a.t0 === undefined ? undefined : c.mark(a.t0)), late = ball ? 0.3 : 0, on = easeOut((c.since - late) / D), ice = c.pal.defence;
  if (ball) mark(g, c, ball, 'handler', clamp(c.since / 0.3));
  if (c.since <= late) return;
  mark(g, c, a.d, 'helper', clamp((c.since - late) / 0.4));
  if (a.t0 !== undefined) track(g, c, a.d, c.mark(a.t0), c.mark(a.t1 ?? c.t), {color: ice, k: 0.8, ahead: a.t1 !== undefined, draw: 0.6});
  if (dist(c.foot(a.d), c.foot(a.man)) > 1.4 && on > 0.4) rule(g, c, c.foot(a.d), c.foot(a.man), smooth(0.4, 1, on), {color: ice, number: a.number ?? false, k: 0.8, a: 0.8});
  if (on > 0.6) mark(g, c, a.man, 'open', clamp((c.since - late - 0.2) / 0.4));
});
/** {d, man, t0, t1, ball?}: the moment a defender leaves his man, once per lesson, with slow motion, `spec.calm` and one word (HELP) above him: his ring and his way, whole where he has been, hollow
 *  where he is going; the thin rule to the man he leaves goes out. Three signs and no waves: the way is what matters. helpCommit is the quiet version */
registerPainter('helpStep', (g, c, a) => {
  const t0 = c.mark(a.t0), t1 = c.mark(a.t1), ice = col(c, a, 'defence'), d = c.foot(a.d), m = c.foot(a.man), on = easeOut(c.since / 0.3), gone = smooth(0.5, 1.2, c.since), ball = threat(c, a, t0);
  if (ball) mark(g, c, ball, 'handler', on);
  track(g, c, a.d, t0, t1, {color: ice, k: 1.25, draw: 0.42});
  mark(g, c, a.d, 'helper', on, {r: 0.6});
  if (gone < 1 && dist(d, m) > 1.6) rule(g, c, d, m, on, {color: ice, number: false, a: 0.9 * (1 - gone)});
});
/** {steps: [{kind: 'help' | 'rotation', id, from, to, word?, at?, with?} | {kind: 'pass', from, to, n?, bend?, with?}], step?, draw?}: the lesson once more on the coach's board, ONE beat after the other.
 *  The way of a player is a whole line, a pass is dashed (lines.ts); ice = defence, gold = attack. with: true = on the same beat as the step before (the run that comes too late, while the ball flies).
 *  A word stands at the end of the way of the man who does it, never beside somebody else: `at` is only taken when it is nearer to him than to the others. The newest step is loud, a rotation steps back
 *  when the next one comes, the passes keep their gold and their number: what is left at the end is the sentence of the lesson */
registerPainter('lessonSteps', (g, c, a) => {
  const S = a.steps as any[], st = a.step ?? 0.48, dr = a.draw ?? 0.34, ice = c.pal.defence, gold = c.pal.attack, r = a.r ?? 0.42, beat: number[] = [], b0 = c.ball();
  S.forEach((s, i) => beat.push(i ? beat[i - 1] + (s.with ? 0 : 1) : 0));
  const last = beat[beat.length - 1], ways = S.map((s) => (s.kind === 'pass' ? bow(pt(c, s.from), pt(c, s.to), s.bend ?? 0.05) : groundPath(c.anim, s.id, c.mark(s.from), c.mark(s.to)))), all = Object.keys(c.anim.players);
  const badgeAt = (b: V2[]): V2 => { const m = cut(b, 0, lengthOf(b) * 0.5), h = m[m.length - 1], w = lerp2(b[0], b[b.length - 1], 0.5), o = dist(w, h) || 1, k = r + 0.34; return [h[0] + ((h[0] - w[0]) / o) * k, h[1] + ((h[1] - w[1]) / o) * k]; };
  const nums = S.flatMap((s, i) => (s.kind === 'pass' && s.n ? [badgeAt(ways[i])] : [])), times = S.flatMap((s) => (s.kind === 'pass' ? [] : [c.mark(s.from), c.mark(s.to)])), then = (id: string, t: number) => c.foot(id, t - c.t);
  S.forEach((s, i) => {
    const age = c.since - beat[i] * st, A = g.globalAlpha, past = beat[i] < last ? smooth(st, st + 0.35, age) : 0;
    if (age <= 0) return;
    const on = easeOut(age / dr);
    if (s.kind === 'pass') {
      const b = ways[i], L = lengthOf(b), n = badgeAt(b);
      way(g, c, 'pass', cut(b, 0.55, Math.max(0.9, L - 0.7)), on, {color: gold, k: 1.25});
      // the ball flies over its line: a point on the line under it says so
      const q = toLine([b0[0], b0[1]], b[0], b[b.length - 1]);
      if (b0[2] > 1.2 && q.u > 0.08 && q.u < 0.92 && q.d < 0.7) { const e = cut(b, 0, L * q.u), z = e[e.length - 1]; pool(g, z[0], z[1], 0.4, '#000000', 0.5 * (1 - c.ink)); beam(g, arc(z[0], z[1], 0.09), {color: gold, w: 0.12, glow: 0.3}, c.ink); }
      mark(g, c, s.to, 'open', clamp((age - 0.12) / 0.3), {r: 0.66, a: mix(1, 0.45, past)});
      if (s.n) { badge(g, String(s.n), n[0], n[1], r * easeLock(clamp((age - 0.08) / 0.28)), gold, c.yaw, c.ink); }
    } else {
      g.globalAlpha = A * mix(1, s.kind === 'help' ? 0.85 : 0.5, past);
      way(g, c, 'run', ways[i], on, {color: ice, k: 1.1, lo: 0.35});
      if (s.word) {
        const e = ways[i][ways[i].length - 1], size = Math.max(s.size ?? 0.6, least(c, e)), t1 = c.mark(s.to), him = then(s.id, t1), mine = s.at && !all.some((id) => id !== s.id && dist(then(id, t1), s.at) < Math.min(dist(him, s.at), dist(e, s.at)));
        // beside the end of his way, where no body, no other way and no number stands: both halves of the word are asked. All of it at fixed play seconds: the word keeps its place while the picture runs
        const wide = size * 0.3 * String(s.word).length, rt = right(c), lines = ways.flatMap((w) => [w, w.map((v) => add(v, rt, wide)), w.map((v) => add(v, rt, -wide))]), body = [t1, Math.max(...times)].flatMap((t) => all.map((id) => then(id, t))).flatMap((p) => { const up = add(p, down(c), -0.7); return [p, add(p, rt, wide), add(p, rt, -wide), up, add(up, rt, wide), add(up, rt, -wide)]; });
        const q = mine ? (s.at as V2) : quietSpot(e, size * 0.5, body, lines, nums, size * 0.5 + 0.55);
        g.globalAlpha *= clamp((age - 0.05) / 0.15);
        floorWord(g, c, s.word, q[0], q[1], size, ice, c.yaw, c.ink);
      }
      g.globalAlpha = A;
    }
  });
});
/** {links: [{id, from, to}], steps?, ends?, size?, passes?: [[from, to]]}: way of every defender who rotates, numbered in the order they leave; steps = one after the other
 *  while frozen. ends = the number stands where he ARRIVES, on the free side of the bodies (the recap). passes = the ball's way over it, last, in gold */
registerPainter('rotationChain', (g, c, a) => {
  const L = a.links as {id: string; from: number | string; to: number | string}[], st = a.step ?? TIMING.step, ice = col(c, a, 'defence'), W = L.map((l) => groundPath(c.anim, l.id, c.mark(l.from), c.mark(l.to))), r = a.size ?? 0.27;
  const all = a.ends ? Object.keys(c.anim.players).map((i) => c.foot(i)) : [], spots: V2[] = [];
  if (a.ends) W.forEach((p) => spots.push(quietSpot(p[p.length - 1], r, all, W, spots, r + 0.62)));
  L.forEach((l, i) => {
    const t0 = c.mark(l.from), t1 = c.mark(l.to), s = a.steps ? clamp((c.since - i * st) / D) : clamp((c.t + 0.2 - t0) / Math.max(0.2, t1 - t0)), q = a.ends ? spots[i] : W[i][0];
    if (s <= 0) return;
    if (a.steps) way(g, c, 'run', W[i], easeOut(s), {color: ice, k: a.ends ? 1 : 0.75, lo: a.ends ? 0.55 : 0.4}); else track(g, c, l.id, t0, t1, {color: ice, k: 0.8});
    badge(g, String(i + 1), q[0], q[1], r * easeLock(clamp((a.ends ? s - 0.35 : s) * 3)), ice, c.yaw, c.ink);
  });
  ((a.passes ?? []) as [any, any][]).forEach(([p, q], i) => {
    const s = clamp((c.since - L.length * st - i * st * 0.5) / D), A = pt(c, p), B = pt(c, q), d = dist(A, B);
    if (s <= 0 || d < 1.4) return;
    way(g, c, 'pass', cut(bow(A, B, 0.06), 0.55, d - 0.55), easeOut(s), {color: c.pal.attack, k: 0.9});
    if (i === a.passes.length - 1) mark(g, c, q, 'open', clamp((c.since - L.length * st - i * st * 0.5 - 0.2) / 0.4), {r: 0.62});
  });
});
/** {id, d: [ids], open?}: two arms close around the ball; the line shows the man they left */
registerPainter('doubleTeam', (g, c, a) => {
  const [x, y] = c.foot(a.id), on = easeOut(c.since / D), ice = c.pal.defence;
  pool(g, x, y, 1.15, ice, 0.3);
  (a.d as string[]).forEach((id, i) => {
    const th = ang([x, y], c.foot(id)), h = 0.86 * on;
    for (const [r, w, k] of [[0.72, 0.085, 1], [0.92, 0.03, 0.6]]) beam(g, arc(x, y, r + 0.3 * (1 - on), th - h, th + h), {color: ice, w, a: k * clamp(c.since / 0.15 - i * 0.8)}, c.ink);
  });
  if (a.open && c.since > 0.3) {
    const q = c.foot(a.open), b = bow([x, y], q, 0.1), s = easeOut((c.since - 0.3) / 0.45), L = lengthOf(b);
    way(g, c, 'pass', cut(b, 1.05, L - 0.65), s, {color: c.pal.attack, k: 0.7});
    mark(g, c, a.open, 'open', clamp((c.since - 0.5) / 0.4));
  }
});
/** {small, big, word?}: two rings of different size joined by a double line */
registerPainter('mismatch', (g, c, a) => {
  const s = c.foot(a.small), b = c.foot(a.big), on = easeOut(c.since / D), O = (id: string) => c.pal[team(id) === 'X' ? 'defence' : 'attack'], L = dist(s, b), th = ang(s, b);
  const sr = 0.4, br = 0.68, P = (r: number, o: number): V2 => [s[0] + Math.cos(th) * r - Math.sin(th) * o, s[1] + Math.sin(th) * r + Math.cos(th) * o];
  if (L > sr + br + 0.1) for (const o of [-0.09, 0.09]) beam(g, edges([P(sr + 0.05, o), P(mix(sr, L - br - 0.05, on), o)], false), {color: c.pal.space, w: 0.032}, c.ink);
  for (const [q, r, id] of [[s, sr, a.small], [b, br, a.big]] as [V2, number, string][]) { pool(g, q[0], q[1], r * 1.5, O(id), 0.4); beam(g, broken(q[0], q[1], r * mix(1.3, 1, on), r > 0.5 ? 4 : 2, 0.12, c.clip * 0.4, on), {color: O(id), w: r > 0.5 ? 0.075 : 0.04}, c.ink); }
});

// ---------------------------------------------------------------- floor: sides, corners, space
/** {sign, word?, ids?}: side of the floor away from the ball, light grows toward the sideline */
const sideWash = (g: G, c: FloorCtx, sign: number, color: string, hi: number, on: number) => {
  const x1 = 7.5 * sign, xs = mix(0.35, 7.5, on) * sign;
  wash(g, edges([[0.35 * sign, 0], [xs, 0], [xs, 11.2], [0.35 * sign, 11.2]]), color, [0.35 * sign, 0], [x1, 0], 0.03, hi, c.ink);
  beam(g, edges([[0.35 * sign, 0.05], [0.35 * sign, 11.2 * on]], false), {color, w: 0.03, a: 0.7, glow: 0.3, fade: {a: [0, 11.2], b: [0, 0], lo: 0.15}}, c.ink);
};
registerPainter('weakSide', (g, c, a) => { const on = easeOut(c.since / 0.45); sideWash(g, c, a.sign, col(c, a, 'space'), 0.26, on); (a.ids ?? []).forEach((id: string, i: number) => mark(g, c, id, team(id) === 'X' ? 'defender' : 'open', clamp((c.since - 0.2 - i * 0.12) / 0.4))); });
/** {sign}: where the ball is; chevrons lean to the ball side */
registerPainter('ballSide', (g, c, a) => {
  const on = easeOut(c.since / 0.45), color = col(c, a, 'attack');
  sideWash(g, c, a.sign, color, 0.2, on);
  for (let i = 0; i < 3; i++) { const u = (i / 3 + c.clip * 0.3) % 1, x = (0.8 + 2.2 * u) * a.sign, k = Math.sin(Math.PI * u) * on; beam(g, edges([[x, 11], [x + 0.32 * a.sign, 10.5], [x, 10]], false), {color, w: 0.05, a: k}, c.ink); }
});
/** {corner | at, word?}: nobody is there: brackets around the corner, soft light that breathes */
registerPainter('emptyCorner', (g, c, a) => {
  const s = Math.sign(a.at?.[0] ?? (a.corner === 'left' ? 1 : -1)), on = easeOut(c.since / D), color = col(c, a, 'space'), x0 = 5.55, x1 = 7.4, y0 = 0.1, y1 = 2.95, br = 0.5 * on, gr = (1 - on) * 0.3;
  const P = (x: number, y: number): V2 => [x * s, y];
  wash(g, edges([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]), color, P(x0, y1), P(x1, y0), 0.05, 0.27 + 0.07 * Math.sin(c.clip * 3.2), c.ink);
  for (const [x, y, u, v] of [[x0 - gr, y0 - gr, 1, 1], [x1 + gr, y0 - gr, -1, 1], [x1 + gr, y1 + gr, -1, -1], [x0 - gr, y1 + gr, 1, -1]]) beam(g, edges([P(x + br * u, y), P(x, y), P(x, y + br * v)], false), {color, w: 0.055}, c.ink);
});
/** {d, o, size?, number?, side?, pair?}: live distance of the closeout in metres: a rule from ring to ring, the figure in its middle or beside it (lines.ts); pair: true = the two shirt numbers under it */
registerPainter('closeoutDistance', (g, c, a) => {
  const on = easeOut(c.since / D);
  mark(g, c, a.o, 'open', on);
  mark(g, c, a.d, 'defender', on);
  rule(g, c, c.foot(a.d), c.foot(a.o), on, {color: col(c, a, 'defence'), size: a.size ?? 0.42, number: a.number, side: a.side, ids: a.pair ? [a.d, a.o] : undefined});
});
/** floor round a player that belongs to him: a disc as wide as the way of the nearest defender, cut by the lines of the court, light only toward its edge, no rings inside (they read as rings of players).
 *  The defender stands on its edge and pushes it in */
const disc = (g: G, c: FloorCtx, o: V2, r: number, color: string, on: number) => {
  const R = r * easeOut(on);
  if (R < 0.45) return;
  const A = g.globalAlpha, k = smooth(0.45, 1.1, r), F = NOW.p.area;
  g.save();
  g.globalAlpha = A * k;
  g.beginPath();
  g.rect(-7.5, 0, 15, 14);
  g.clip();
  const gr = (h: string, a: number, b: number) => { const q = g.createRadialGradient(o[0], o[1], R * 0.2, o[0], o[1], R); q.addColorStop(0, tint(h, a)); q.addColorStop(0.7, tint(h, mix(a, b, 0.45))); q.addColorStop(1, tint(h, b)); return q; };
  if (c.ink < 0.5) { g.fillStyle = gr('#000000', 0.06 * F, 0.24 * F); g.fill(arc(o[0], o[1], R)); }
  g.fillStyle = gr(color, 0.08 * F, 0.42 * F);
  g.fill(arc(o[0], o[1], R));
  beam(g, arc(o[0], o[1], R), {color, w: 0.03, a: 0.9, glow: 0.4}, c.ink);
  g.restore();
};
/** {id | at: [x, y], by?, max?, ring?: true = his ring as well}: how much floor he has: nobody of the defence (or not the named defender) is inside the disc; live. `at` = the floor of a place, for
 *  instance the one a defender has just left (no man, no ring); max = metres a disc never grows beyond */
registerPainter('room', (g, c, a) => {
  const o: V2 = a.at ?? c.foot(a.id), L = a.by ? dist(c.foot(a.by), o) : Math.min(...others(c, 'X').map((q) => dist(q.p, o)));
  disc(g, c, o, Math.min(L - 0.5, a.max ?? 99), col(c, a, 'attack'), c.since / (a.draw ?? 0.6));
  if (a.ring && !a.at) mark(g, c, a.id, 'open', easeOut(c.since / D));
});
/** {d, o, from?, n?, size?, tail?: metres, number?, room?, side?: 1 | -1 = the figure rather right or left of the rule as the camera sees it, open?: false = no ring at the receiver, 'still' = it is
 *  there already, pair?: the two shirt numbers, at?}: ONE rotation as a coach counts it: behind the defender the way he has run (whole line), in front of him the metres that are still missing: one rule from
 *  ring to ring with the figure in its middle, live. room = the disc of the floor that belongs to the receiver, measured to the SAME defender, shrinks with it. {d, o} alone = a plain distance.
 *  at: [x, y] = the figure stands still on this place, taken only while it is less than LIMIT.figure from the rule */
registerPainter('chase', (g, c, a) => {
  const d = c.foot(a.d), o = c.foot(a.o), L = dist(d, o), on = easeOut(c.since / D), ice = col(c, a, 'defence'), rt = right(c), dn = down(c), size = Math.min(a.size ?? 0.5, 0.72);
  if (a.room) disc(g, c, o, L - 0.5, c.pal.attack, a.room === 'still' ? 1 : c.since / 0.6);
  if (a.from !== undefined) { const t0 = c.mark(a.from); if (c.t > t0 + 0.05) track(g, c, a.d, t0, c.t, {color: ice, k: 0.6, ahead: false, tail: a.tail ?? 3.5}); }
  if (a.open !== false) mark(g, c, a.o, 'open', a.open === 'still' ? 1 : on);
  mark(g, c, a.d, 'helper', on);
  const h = Math.max(size, least(c, lerp2(d, o, 0.5))), own = a.at && toLine(a.at, d, o).d - h * 0.5 < LIMIT.figure;
  rule(g, c, d, o, on, {color: ice, size, number: a.number !== false && !own, side: a.side, ids: a.pair ? [a.d, a.o] : undefined});
  if (own && a.number !== false && c.since > 0.12) figure(g, c, L, 'm', a.at, size);
  // the order number: behind him seen from the receiver, but on the side of the camera, so that neither his body nor the rule covers it
  if (a.n) { const th = ang(d, o), v: V2 = [-Math.cos(th) + 0.8 * dn[0], -Math.sin(th) + 0.8 * dn[1]], l = Math.hypot(v[0], v[1]), q = l > 0.35 ? add(d, [v[0] / l, v[1] / l], 0.98) : add(d, rt, -0.98 * (a.side ?? 1)); badge(g, String(a.n), q[0], q[1], (a.r ?? 0.34) * easeLock(clamp(c.since / 0.3)), ice, c.yaw, c.ink); }
});
/** {ids?, numbers?}: hull and distances of the attackers */
registerPainter('spacingGrid', (g, c, a) => {
  const ids = (a.ids ?? Object.keys(c.anim.players).filter((i) => team(i) === 'O')) as string[], P = ids.map((i) => c.foot(i)), H = hull(P), m = centre(H), on = easeOut(c.since / 0.5), color = col(c, a, 'space');
  if (H.length < 3) return;
  wash(g, edges(H), color, m, H[0], 0.05, 0.12, c.ink);
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const hi = H.indexOf(P[i]), hj = H.indexOf(P[j]), edge = hi >= 0 && hj >= 0 && (Math.abs(hi - hj) === 1 || Math.abs(hi - hj) === H.length - 1); if (!edge) beam(g, edges([P[i], lerp2(P[i], P[j], on)], false), {color, w: 0.014, a: 0.3, glow: 0.2, under: 0.3}, c.ink); }
  H.forEach((p, i) => {
    const q = H[(i + 1) % H.length], L = dist(p, q);
    beam(g, edges([lerp2(p, q, 0.55 / L), lerp2(p, q, mix(0.55 / L, 1 - 0.55 / L, on))], false), {color, w: 0.028, a: 0.9}, c.ink);
    if (a.numbers !== false && c.since > 0.3 && L > 1.5) { const h = lerp2(p, q, 0.5), o = toLine(m, p, q), k = 0.42 / (o.d || 1); floorWord(g, c, L.toFixed(1), clamp(h[0] + (o.at[0] - m[0]) * k, -7.1, 7.1), h[1] + (o.at[1] - m[1]) * k, a.size ?? 0.34, c.pal.ink, c.yaw, c.ink); }
  });
  ids.forEach((id) => mark(g, c, id, 'attacker', on));
});
/** {id, frames: [{t, polygon}]}: floor he reaches before any defender, morphing between the measured polygons */
registerPainter('freeSpace', (g, c, a) => {
  const F = a.frames as {t: number; polygon: V2[]; area_m2: number}[], i = Math.max(0, F.findIndex((f, k) => k === F.length - 1 || F[k + 1].t > c.t)), A = F[i], B = F[Math.min(F.length - 1, i + 1)], u = B.t > A.t ? clamp((c.t - A.t) / (B.t - A.t)) : 0;
  const o = c.foot(a.id), on = easeOut(c.since / 0.45), color = col(c, a, 'space');
  // the polygon has one point per direction: average neighbours so that it reads as an area and not as a star
  const raw = A.polygon.map((p, k) => { const q = lerp2(p, B.polygon[k] ?? p, u); return [q[0] - o[0], q[1] - o[1]] as V2; }), N = raw.length;
  const P = raw.map((_, k) => { let x = 0, y = 0, s = 0; for (let j = -2; j <= 2; j++) { const w = [0.4, 0.24, 0.06][Math.abs(j)], q = raw[(k + j + N) % N]; x += q[0] * w; y += q[1] * w; s += w; } return [o[0] + (x / s) * on, o[1] + (y / s) * on] as V2; });
  if (area(P) < 0.3) return;
  const R = Math.max(...P.map((p) => dist(p, o))), b = blob(P);
  g.save();
  g.clip(b);
  pool(g, o[0], o[1], R * 1.5, '#000000', 0.32 * (1 - c.ink));
  pool(g, o[0], o[1], R * 1.35, color, 0.5);
  for (let k = 1; k < 5; k++) { const r = (((k / 4 + c.clip * 0.16) % 1) + 0.12) * R; beam(g, arc(o[0], o[1], r), {color, w: 0.016, a: 0.35 * (1 - r / R / 1.15), glow: 0.3, under: 0}, c.ink); }
  g.restore();
  beam(g, b, {color, w: 0.042, a: 0.95}, c.ink);
});

// ---------------------------------------------------------------- advantage and numbers
/** {a, d}: wedge between the beaten defender and the line to the rim, and how far off the line he is */
registerPainter('advantagePulse', (g, c, a) => {
  const p = c.foot(a.a), d = c.foot(a.d), on = easeOut(c.since / D), gold = col(c, a, 'attack'), l = toLine(d, p, HOOP), dir = ang(p, HOOP), tip = lerp2(p, HOOP, on), far = Math.max(l.d, 0.3), base = add(p, [Math.cos(dir), Math.sin(dir)], 0.5);
  const back = l.u < 0.02 ? d : l.at;
  wash(g, edges([p, tip, d]), gold, d, tip, 0.05, 0.42, c.ink);
  // nobody has run it yet: the way to the rim is hollow, how far the defender is off it is a distance
  hollow(g, c, [base, lerp2(HOOP, p, 0.3 / (dist(p, HOOP) || 1))], on, {color: gold});
  if (far > 0.9 && l.u >= 0.02) rule(g, c, back, d, on, {color: c.pal.defence, number: false});
  mark(g, c, a.d, 'beaten', on);
  mark(g, c, a.a, 'handler', on);
});
/** {id, side?, size?, plus?, t?}: ring that empties with the time until the nearest defender can contest (live), and the seconds; plus = what a screen in
 *  his way still costs him at `t` */
registerPainter('contestClock', (g, c, a) => {
  const p = c.foot(a.id), q = contest(p, others(c, 'X')), s = Math.min(a.max ?? 1.2, q.s + (a.plus ? a.plus * (1 - clamp((c.t - c.mark(a.t)) / a.plus)) : 0)), color = col(c, a, 'attack'), on = easeOut(c.since / D), r = 0.66, a0 = Math.PI / 2 + ((c.yaw * Math.PI) / 180), f = s / (a.max ?? 1.2);
  pool(g, p[0], p[1], 1.35, color, 0.45);
  beam(g, arc(p[0], p[1], r), {color: c.pal.space, w: 0.02, a: 0.5, glow: 0.4}, c.ink);
  if (f > 0.02) beam(g, arc(p[0], p[1], r, a0, a0 + Math.PI * 2 * f * on), {color, w: 0.1}, c.ink);
  // the seconds stand below the ring; side = degrees round it (90 = right, -90 = left), clear of the ring at every size
  if (a.number !== false && c.since > 0.15) { const z = ((a.side ?? 0) * Math.PI) / 180, h = a.size ?? 0.4, m = add(add(p, down(c), (0.92 + h / 2) * Math.cos(z) + 0.12 * Math.abs(Math.sin(z))), right(c), (0.8 + 1.25 * h) * Math.sin(z)); figure(g, c, s, 's', m, h); }
});
/** {att: [ids], def: [ids]}: more attackers than defenders. The free man has the heavy ring, the others thin ones, the defenders of the place open ones, so 3 against 2 can be counted. When as many
 *  defenders as attackers are there, ringing them all shows nothing: then only the ONE defender who has two men, a rule to each of them (measured: he is the nearest to both) */
registerPainter('superiority', (g, c, a) => {
  const O = (a.att as string[]).map((id) => ({id, p: c.foot(id)})), X = (a.def as string[]).map((id) => ({id, p: c.foot(id)})), on = easeOut(c.since / 0.45), later = clamp((c.since - 0.35) / 0.4), P = O.map((o) => o.p);
  const two = a.all || O.length > X.length ? null : twoMen(O, others(c, 'X'));
  if (two) {
    const d = c.foot(two.d);
    two.men.forEach((id, i) => { const o = c.foot(id), k = clamp((c.since - 0.3 - i * 0.25) / D); if (k > 0 && dist(d, o) > 1.5) rule(g, c, d, o, easeOut(k), {color: c.pal.defence, number: i === 1 && a.number !== false, size: a.size ?? 0.42}); });
    O.forEach((o) => mark(g, c, o.id, o.id === two.men[1] ? 'open' : 'attacker', o.id === two.men[1] ? later : on));
    mark(g, c, two.d, 'helper', on);
    return;
  }
  const m = pairs(O, X), free = m.free;
  if (P.length > 2) wash(g, edges(hull(P)), c.pal.attack, centre(P), P[0], 0.03, 0.12 * NOW.p.area, c.ink);
  O.forEach((o) => mark(g, c, o.id, free.includes(o.id) ? 'open' : 'attacker', free.includes(o.id) ? later : on));
  X.forEach((d) => mark(g, c, d.id, 'defender', on));
});

// ---------------------------------------------------------------- cause and consequence, decisions
/** {steps: [{at, word?}], step?}: numbered nodes joined by a line, in the order things happened; nodes are where they happened */
registerPainter('breakdownChain', (g, c, a) => {
  const S = a.steps as {at: V2; word?: string}[], st = a.step ?? TIMING.step, gold = c.pal.attack;
  // words as large as they are drawn (never under 34 px on the screen), every one beside its number and away from the other words and lines
  const size = Math.max(a.size ?? 0.4, ...S.map((q) => c.cap(q.at))), W = wordSpots(S.map((q) => q.at), S.map((q) => q.word), size, right(c), down(c), 0.36, Object.keys(c.anim.players).map((i) => c.foot(i)), c.across);
  S.forEach((s, i) => {
    const u = clamp((c.since - i * st) / D);
    if (u <= 0) return;
    if (i) { const p = S[i - 1].at, L = dist(p, s.at); if (L > 0.75) run(g, c, cut(bow(p, s.at, 0.1), 0.34, L - 0.3), easeOut(u), {color: gold, w: 0.045, lo: 0.4}); }
    const last = i === S.length - 1, k = easeLock(clamp((c.since - i * st - (i ? 0.16 : 0)) / 0.3));
    if (k > 0.01) badge(g, String(i + 1), s.at[0], s.at[1], (last ? 0.36 : 0.29) * k, last ? gold : c.pal.space, c.yaw, c.ink);
    if (k > 0.5 && W[i]) floorWord(g, c, s.word!, W[i]!.at[0], W[i]!.at[1], size, c.pal.ink, c.yaw, c.ink, W[i]!.align);
  });
});
/** {from, options: [{to, value, kind, over?}], taken, step?, lock?}: the real options one after the other with a ring filled to their value; at `lock` the
 *  chosen one turns gold and the others step back */
registerPainter('decisionTree', (g, c, a) => {
  const p = pt(c, a.from), O = a.options as {to: any; value: number; kind?: string; over?: boolean}[], st = a.step ?? 0.5, lock = a.lock ?? O.length * st + 0.3, L = smooth(lock, lock + 0.3, c.since), gold = c.pal.attack, ice = c.pal.space;
  mark(g, c, a.from, 'handler', clamp(c.since / 0.35));
  const order = O.map((_, i) => i).sort((i, j) => (i === a.taken ? 1 : 0) - (j === a.taken ? 1 : 0));
  for (const i of order) {
    const o = O[i], u = clamp((c.since - 0.12 - i * st) / D), take = i === a.taken, A = g.globalAlpha;
    if (u <= 0) continue;
    const q = pt(c, o.to), W = dist(p, q) || 1, rim = o.to === 'rim', r = 0.5, bend = rim ? 0 : (q[0] - p[0]) * (HOOP[1] - p[1]) - (q[1] - p[1]) * (HOOP[0] - p[0]) > 0 ? 0.1 : -0.1;
    const b = bow(p, q, bend), color = take ? blend(ice, gold, L) : ice, pts = cut(b, 0.68, Math.max(0.9, lengthOf(b) - (rim ? 0.55 : r + 0.12)));
    g.globalAlpha = A * (take ? 1 : mix(1, 0.24, L));
    // over the top: the arc is in the air (fx passArc), with its own drop line; a second line on the floor would be a second pass
    if (W > 1.3 && !o.over) { if (o.kind === 'pass' || (o.to !== 'rim' && !o.kind)) way(g, c, 'pass', pts, easeOut(u), {color, k: take ? mix(0.8, 1.1, L) : 0.8}); else if (o.kind === 'shot') beam(g, poly(cut(pts, 0, lengthOf(pts) * easeOut(u))), {color, w: LINES.shot.w, a: LINES.shot.a, glow: LINES.shot.glow}, c.ink); else hollow(g, c, pts, easeOut(u), {color}); }
    const v = easeOut((c.since - 0.12 - i * st - 0.2) / 0.4);
    if (v > 0) {
      pool(g, q[0], q[1], r * 1.6, color, take ? mix(0.25, 0.6, L) : 0.25);
      beam(g, arc(q[0], q[1], r), {color, w: 0.018, a: 0.5, glow: 0.4}, c.ink);
      const a0 = Math.PI / 2 + (c.yaw * Math.PI) / 180;
      beam(g, arc(q[0], q[1], r, a0, a0 + Math.PI * 2 * clamp(o.value) * v), {color, w: take ? mix(0.075, 0.1, L) : 0.075}, c.ink);
    }
    g.globalAlpha = A;
  }
});
/** {at, text, size?, dx?, dy?}: word or number on the floor (words that need a quiet place: spec.labels, vfx/labels.ts) */
registerPainter('floorWord', (g, c, a) => { const p = pt(c, a.at); floorWord(g, c, a.text, p[0] + (a.dx ?? 0), p[1] + (a.dy ?? 0), a.size ?? 0.42, a.color ?? c.pal[(a.role ?? 'ink') as Role], a.yaw ?? c.yaw, c.ink); });
/** soft light pool or shade around points: {at: [..], r?, role?} */
registerPainter('glow', (g, c, a) => { for (const q of (a.at ?? [a.id]) as any[]) { const p = pt(c, q); pool(g, p[0], p[1], a.r ?? 1.4, col(c, a, 'space'), a.a ?? 0.35); } });

// ---------------------------------------------------------------- V002 (Lithuania Horns double cut, owner brief 26 Dec 2026): opt-in, used only by the specs that name them
/** {id, from, to, color?}: the way a HELP defender runs, dashed and soft red (a reaction, not an error): drawn up to his feet, with his helper ring */
registerPainter('helpPath', (g, c, a) => {
  const t0 = c.mark(a.from), t1 = c.mark(a.to), color = a.color ?? '#E8908A', now = clamp(c.t, t0, t1), on = easeOut(c.since / 0.3);
  if (now - t0 < 0.03) { mark(g, c, a.id, 'helper', on, {color, r: 0.6}); return; }
  const pts = groundPath(c.anim, a.id, t0, now);
  if (lengthOf(pts) > 0.2) run(g, c, pts, 1, {color, w: 0.05, a: 0.9, lo: 0.35, dash: [0.22, 0.16], glow: 0.4, arrow: true});
  mark(g, c, a.id, 'helper', on, {color, r: 0.6});
});
/** {helper, at: [x, y] engine metres, r0, rmax, color?}: SPACE REVEAL, a soft gold zone at the spot the help defender guarded: it grows while he moves away
 *  from it and shrinks when he comes back (radius = his distance from the spot minus r0, never more than rmax, and never over another defender listed in `others`: it stays empty floor). Measured on the drawn body, not drawn by hand */
registerPainter('spaceReveal', (g, c, a) => {
  const at = a.at as V2, color = a.color ?? c.pal.attack, free = Math.min(...((a.others ?? []) as string[]).map((id) => dist(c.foot(id), at) - (a.ro ?? 0.55)), 99);
  const R = clamp(Math.min(dist(c.foot(a.helper), at) - (a.r0 ?? 0.6), free), 0, a.rmax ?? 1.8) * easeOut(c.since / 0.35);
  if (R < 0.08) return;
  pool(g, at[0], at[1], R * 1.35, color, 0.34 * (1 - 0.5 * c.ink));
  pool(g, at[0], at[1], R * 0.9, color, 0.22 * (1 - 0.5 * c.ink));
  beam(g, arc(at[0], at[1], R), {color, w: 0.026, a: 0.75, glow: 0.5}, c.ink);
});
/** {id, t, color?}: BEFORE & AFTER, a semi-transparent footprint where a player stood at play second t (hollow ring + soft shadow), a thin dotted link to where he is now */
registerPainter('ghostSpot', (g, c, a) => {
  const t = c.mark(a.t), p = c.foot(a.id, t - c.t), q = c.foot(a.id), color = a.color ?? c.pal.defence, on = easeOut(c.since / 0.25), A = g.globalAlpha;
  g.globalAlpha = A * on;
  pool(g, p[0], p[1], 0.75, '#000000', 0.18 * (1 - c.ink));
  pool(g, p[0], p[1], 0.62, color, 0.22);
  beam(g, broken(p[0], p[1], 0.5, 2, 0.36, ang([0, 0], down(c)) - Math.PI * 0.32, 1), {color, w: 0.04, a: 0.55, glow: 0.3, cap: 'round'}, c.ink);
  if (dist(p, q) > 1.2) beam(g, edges([lerp2(p, q, 0.55 / dist(p, q)), lerp2(q, p, 0.62 / dist(p, q))], false), {color, w: 0.022, a: 0.5, dash: [0.08, 0.14], glow: 0}, c.ink);
  g.globalAlpha = A;
});
