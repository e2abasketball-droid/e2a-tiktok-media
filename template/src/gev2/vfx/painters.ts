// E2A Graphics Engine V2, tactical effects drawn on the floor. Every painter reads the DRAWN bodies (c.foot) and measures it takes itself, so
// a graphic opens, closes and moves with the play. Colours come from the palette: attack = gold, defence and space = ice / white, error = red
// (only for a defensive error). Names, purpose and arguments of every effect: vfx/catalogue.ts and docs/graphics-engine-v2/VFX.md.
import type {FloorCtx, Palette} from '../floorLayer';
import {registerPainter} from '../floorLayer';
import type {V2} from './geom';
import {area, bow, centre, clamp, contest, cut, dist, easeLock, easeOut, groundPath, HOOP, hull, lengthOf, lerp2, mix, pairs, passWindow, smooth, speedAt, team, TIMING, toLine} from './geom';
import {arc, badge, beam, blend, blob, broken, edges, floorFigure, floorText, head, poly, pool, tint, wash} from './light';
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
/** a word or a number on the wood, size = cap height in metres, on screen never under 34 px */
const floorWord = (g: CanvasRenderingContext2D, c: FloorCtx, text: string, x: number, y: number, size: number, color: string, yaw: number, ink: number, align?: CanvasTextAlign) => floorText(g, text, x, y, Math.max(size, c.cap([x, y])), color, yaw, ink, align);
/** a measured figure on the wood with its unit: 7.3 m, 0.4 s */
const figure = (g: CanvasRenderingContext2D, c: FloorCtx, v: number, unit: string, m: V2, size: number) => floorFigure(g, v.toFixed(1), unit, m[0], m[1], Math.max(size, c.cap(m)), c.pal.ink, c.yaw, c.ink);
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

// ---------------------------------------------------------------- who: rings under the bodies
type RingState = {role: Role; arcs: number; gap: number; spin: number; w: number; pool: number; r: number; a: number};
export const RING: Record<string, RingState> = {
  handler: {role: 'attack', arcs: 3, gap: 0.14, spin: 0.7, w: 0.058, pool: 0.42, r: 1, a: 1},
  attacker: {role: 'attack', arcs: 3, gap: 0.3, spin: 0.45, w: 0.04, pool: 0.24, r: 0.94, a: 0.85},
  defender: {role: 'defence', arcs: 4, gap: 0.36, spin: -0.4, w: 0.04, pool: 0.22, r: 0.94, a: 0.85},
  helper: {role: 'defence', arcs: 2, gap: 0.42, spin: 0, w: 0.058, pool: 0.34, r: 1, a: 1},
  beaten: {role: 'defence', arcs: 7, gap: 0.56, spin: -0.18, w: 0.034, pool: 0.08, r: 0.86, a: 0.7},
  open: {role: 'attack', arcs: 1, gap: 0, spin: 0, w: 0.05, pool: 0.5, r: 1.04, a: 1},
  error: {role: 'error', arcs: 3, gap: 0.2, spin: 0.5, w: 0.055, pool: 0.4, r: 1, a: 1},
};
const mark = (g: G, c: FloorCtx, id: string, state: string, on = 1, o: {r?: number; color?: string; a?: number} = {}) => {
  const S = RING[state] ?? RING.attacker, [x, y] = c.foot(id), color = o.color ?? c.pal[S.role], r = (o.r ?? 0.52) * S.r * mix(1.25, 1, easeOut(on)), A = g.globalAlpha;
  g.globalAlpha = A * S.a * (o.a ?? 1) * clamp(on * 1.6);
  pool(g, x, y, r * 1.55, color, S.pool * (1 - 0.5 * c.ink));
  // the helper's ring looks at the ball; the others turn slowly, every player with his own phase
  const b = c.ball(), sp = state === 'helper' ? ang([x, y], [b[0], b[1]]) - Math.PI * 0.29 : c.clip * S.spin + Number(id.replace(/\D/g, '')) * 1.3;
  beam(g, broken(x, y, r, S.arcs, S.gap, sp, on), {color, w: S.w, cap: S.gap > 0.5 ? 'butt' : 'round'}, c.ink);
  if (state === 'handler') beam(g, broken(x, y, r * 1.24, 2, 0.62, -c.clip * 0.5, on), {color, w: 0.02, a: 0.75, under: 0.4}, c.ink);
  if (state === 'open') { const u = (c.clip % 1.3) / 1.3; beam(g, arc(x, y, r * (1.05 + 0.75 * easeOut(u))), {color, w: 0.03 * (1 - 0.6 * u), a: 0.65 * (1 - u) ** 1.5, under: 0.4}, c.ink); }
  g.globalAlpha = A;
};
/** {ids | id, state?, r?} */
registerPainter('playerRing', (g, c, a) => { for (const id of (a.ids ?? [a.id]) as string[]) mark(g, c, id, a.state ?? (team(id) === 'X' ? 'defender' : 'attacker'), clamp(c.since / 0.4), a); });

// ---------------------------------------------------------------- where: routes
/** {id, from, to, lead?, tail?}: written on the floor by the body itself, arrow just ahead of him; tail = seconds that stay visible */
registerPainter('bodyRoute', (g, c, a) => {
  const t0 = c.mark(a.from), t1 = c.mark(a.to), now = Math.min(t1, c.t + (a.lead ?? 0.3));
  if (now <= t0 + 0.05) return;
  run(g, c, groundPath(c.anim, a.id, a.tail ? Math.max(t0, c.t - a.tail) : t0, now), 1, {color: col(c, a, team(a.id) === 'X' ? 'defence' : 'attack'), w: a.w ?? 0.068, lo: a.lo ?? 0.12});
});
/** {id, from, to}: what comes next, dashed; the part he has already run disappears */
registerPainter('ghostRoute', (g, c, a) => {
  const t0 = Math.max(c.mark(a.from), c.t), t1 = c.mark(a.to);
  if (t1 - t0 < 0.1) return;
  const pts = groundPath(c.anim, a.id, t0, t1), L = lengthOf(pts), color = col(c, a, team(a.id) === 'X' ? 'defence' : 'attack'), p = easeOut(c.since / (a.draw ?? 0.5));
  if (L < 0.5) return;
  run(g, c, pts, p, {color, w: a.w ?? 0.05, a: a.a ?? 0.85, lo: 0.55, dash: [0.2, 0.2], off: -c.clip * 0.35, from: 0.55});
  const e = pts[pts.length - 1];
  if (p > 0.9) beam(g, broken(e[0], e[1], 0.42, 8, 0.45, 0), {color, w: 0.026, a: 0.7 * smooth(0.9, 1, p)}, c.ink);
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
  beam(g, poly([lerp2(p, q, s0), e]), {color, w: 0.026, a: 0.75, dash: [0.16, 0.24], off: -c.clip * 1.5, glow: 0.4, under: 0.3}, c.ink);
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
/** {screener, defender, at, t, held?}: wall of light at the contact, shock arcs on the side of the defender; the wall stays as long as he is held */
registerPainter('screenImpact', (g, c, a) => {
  const t = c.mark(a.t), s = c.foot(a.screener), d = c.foot(a.defender), live = smooth(-0.15, 0.1, c.t - t) * (1 - smooth(0.1, 0.5, dist(s, d) - 0.95));
  const m = a.at && live < 0.02 ? (a.at as V2) : lerp2(s, d, 0.5), th = ang(s, d), color = col(c, a, 'attack'), age = a.clock === 'clip' ? c.since - (a.delay ?? 0) : c.t - t;
  const hit = age >= 0 ? easeLock(age / 0.22) : 0, wall = 0.86 * hit, nx = -Math.sin(th), ny = Math.cos(th), bend = 0.1;
  if (age < 0) return;
  const hold = a.held ? 1 - 0.8 * smooth(a.held, a.held + 0.3, age) : 1, A = g.globalAlpha;
  pool(g, m[0], m[1], 1.05, color, 0.5 * Math.exp(-age * 1.6) + 0.16);
  g.globalAlpha = A * hold;
  const w = Array.from({length: 13}, (_, i) => { const v = (i / 12 - 0.5) * 2; return [m[0] + nx * v * wall - Math.cos(th) * bend * v * v, m[1] + ny * v * wall - Math.sin(th) * bend * v * v] as V2; });
  beam(g, poly(w), {color, w: 0.1, glow: 1.25}, c.ink);
  g.globalAlpha = A;
  for (let i = 0; i < 3; i++) {
    const u = (age - i * 0.13) / 0.8;
    if (u <= 0 || u >= 1) continue;
    const r = 0.45 + 1.35 * easeOut(u), h = 1.05 - 0.25 * u;
    beam(g, arc(m[0], m[1], r, th - h, th + h), {color: i ? c.pal.defence : color, w: 0.06 * (1 - 0.6 * u), a: (1 - u) ** 1.3}, c.ink);
  }
});
/** {d, man, t0, target?}: line from the man he guards to the helper, thinner and broken the farther he goes; his man lights up */
registerPainter('helpCommit', (g, c, a) => {
  const d = c.foot(a.d), m = c.foot(a.man), L = dist(d, m), on = easeOut(c.since / D), ice = c.pal.defence, th = ang(m, d);
  const from: V2 = [m[0] + Math.cos(th) * 0.6, m[1] + Math.sin(th) * 0.6], to: V2 = [d[0] - Math.cos(th) * 0.6, d[1] - Math.sin(th) * 0.6], far = smooth(1.6, 4.5, L);
  mark(g, c, a.d, 'helper', clamp(c.since / 0.4));
  if (L > 1.4) beam(g, poly([to, lerp2(to, from, on)]), {color: ice, w: mix(0.055, 0.032, far), a: mix(0.95, 0.75, far), dash: [mix(0.4, 0.14, far), mix(0.08, 0.22, far)], under: 0.8}, c.ink);
  if (on > 0.6) mark(g, c, a.man, 'open', clamp((c.since - 0.2) / 0.4));
  // his own way to the ball
  if (a.t0 !== undefined) { const t0 = c.mark(a.t0); if (c.t > t0 + 0.1) run(g, c, groundPath(c.anim, a.d, t0, Math.min(c.t + 0.12, c.mark(a.t1 ?? 1e9))), 1, {color: ice, w: 0.045, a: 0.55, lo: 0.1, arrow: false}); }
});
/** {d, man, t0, t1}: the moment a defender leaves his man, LOUD: the whole way he goes as one wide arrow, two waves run out of his ring, and the thread to the man he leaves
 *  breaks. For half a second with slow motion, `spec.calm` and one word (HELP) above him; helpCommit is the quiet version */
registerPainter('helpStep', (g, c, a) => {
  const t0 = c.mark(a.t0), t1 = c.mark(a.t1), ice = col(c, a, 'defence'), d = c.foot(a.d), m = c.foot(a.man), L = dist(d, m), th = ang(d, m), on = easeOut(c.since / 0.3), way = groundPath(c.anim, a.d, t0, t1);
  for (let i = 0; i < 2; i++) { const u = (c.since - i * 0.2) / 0.75; if (u > 0 && u < 1) beam(g, arc(d[0], d[1], 0.5 + 1.7 * easeOut(u)), {color: ice, w: 0.09 * (1 - 0.6 * u), a: (1 - u) ** 1.2}, c.ink); }
  run(g, c, way, easeOut(c.since / 0.42), {color: ice, w: 0.12, lo: 0.3});
  mark(g, c, a.d, 'helper', on, {r: 0.6});
  // the thread to his man: whole at first, then only pieces of it
  const gone = smooth(0.25, 0.9, c.since);
  if (L > 1.6) {
    const line = edges([add(d, [Math.cos(th), Math.sin(th)], 0.75), add(m, [Math.cos(th), Math.sin(th)], -0.7)], false), k = 0.9 - 0.45 * gone;
    beam(g, line, {color: ice, w: 0.05, a: k, under: 0.8, core: false}, c.ink);
    beam(g, line, {color: ice, w: 0.05, a: k, dash: [mix(0.5, 0.12, gone), mix(0.02, 0.3, gone)], cap: 'butt', glow: 0, under: 0}, c.ink);
  }
});
/** {steps: [{kind: 'help' | 'rotation', id, from, to, word?, at?} | {kind: 'pass', from, to, n?, bend?}], step?, draw?}: the lesson once more on the coach's board, ONE step per beat. The way
 *  of a player is a whole line, a pass is dashed (the language of every coach's board); ice = defence, gold = attack. The newest step is loud, a rotation steps back when the
 *  next one comes, the passes keep their gold and their number: what is left at the end is the sentence of the lesson */
registerPainter('lessonSteps', (g, c, a) => {
  const S = a.steps as any[], st = a.step ?? 0.48, dr = a.draw ?? 0.34, ice = c.pal.defence, gold = c.pal.attack;
  S.forEach((s, i) => {
    const age = c.since - i * st, A = g.globalAlpha, past = i < S.length - 1 ? smooth(st, st + 0.35, age) : 0;
    if (age <= 0) return;
    const on = easeOut(age / dr);
    if (s.kind === 'pass') {
      const p = pt(c, s.from), q = pt(c, s.to), b = bow(p, q, s.bend ?? 0.05), L = lengthOf(b), m = cut(b, 0, L * 0.5), h = m[m.length - 1], w = lerp2(p, q, 0.5), o = dist(w, h) || 1, k = (a.r ?? 0.42) + 0.34;
      run(g, c, cut(b, 0.55, Math.max(0.9, L - 0.7)), on, {color: gold, w: 0.1, lo: 0.6, dash: [0.34, 0.24]});
      mark(g, c, s.to, 'open', clamp((age - 0.12) / 0.3), {r: 0.66, a: mix(1, 0.45, past)});
      if (s.n) badge(g, String(s.n), h[0] + ((h[0] - w[0]) / o) * k, h[1] + ((h[1] - w[1]) / o) * k, (a.r ?? 0.42) * easeLock(clamp((age - 0.08) / 0.28)), gold, c.yaw, c.ink);
    } else {
      g.globalAlpha = A * mix(1, s.kind === 'help' ? 0.8 : 0.3, past);
      run(g, c, groundPath(c.anim, s.id, c.mark(s.from), c.mark(s.to)), on, {color: ice, w: 0.1, lo: 0.35});
      if (s.word && s.at) { g.globalAlpha *= clamp((age - 0.05) / 0.15); floorWord(g, c, s.word, s.at[0], s.at[1], s.size ?? 0.6, ice, c.yaw, c.ink); }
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
    run(g, c, W[i], a.steps ? easeOut(s) : s, {color: ice, w: a.ends ? 0.085 : 0.06, lo: a.ends ? 0.55 : 0.4});
    badge(g, String(i + 1), q[0], q[1], r * easeLock(clamp((a.ends ? s - 0.35 : s) * 3)), ice, c.yaw, c.ink);
  });
  ((a.passes ?? []) as [any, any][]).forEach(([p, q], i) => {
    const s = clamp((c.since - L.length * st - i * st * 0.5) / D), A = pt(c, p), B = pt(c, q), d = dist(A, B);
    if (s <= 0 || d < 1.4) return;
    run(g, c, cut(bow(A, B, 0.06), 0.55, d - 0.55), easeOut(s), {color: c.pal.attack, w: 0.06, lo: 0.5, dash: [0.26, 0.2]});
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
    run(g, c, cut(b, 1.05, L - 0.65), s, {color: c.pal.attack, w: 0.045, dash: [0.2, 0.17], off: -c.clip * 0.8, lo: 0.4});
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
  beam(g, edges([[0.35 * sign, 0.05], [0.35 * sign, 11.2 * on]], false), {color, w: 0.035, a: 0.8, dash: [0.3, 0.26], fade: {a: [0, 11.2], b: [0, 0], lo: 0.15}}, c.ink);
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
/** {d, o}: live distance of the closeout in metres, one tick per metre */
registerPainter('closeoutDistance', (g, c, a) => {
  const d = c.foot(a.d), o = c.foot(a.o), L = dist(d, o), th = ang(d, o), on = easeOut(c.since / D), ice = col(c, a, 'defence'), n: V2 = [-Math.sin(th), Math.cos(th)];
  const P = (r: number): V2 => [o[0] - Math.cos(th) * r, o[1] - Math.sin(th) * r], r0 = 0.6, r1 = Math.max(r0 + 0.05, L - 0.55);
  mark(g, c, a.o, 'open', on);
  mark(g, c, a.d, 'defender', on);
  if (L < 1.3) return;
  beam(g, edges([P(r1), P(mix(r1, r0, on))], false), {color: ice, w: 0.045, fade: {a: P(r1), b: P(r0), lo: 0.5}}, c.ink);
  for (let r = 1; r < L - 0.6; r++) beam(g, edges([add(P(r), n, 0.14 * on), add(P(r), n, -0.14 * on)], false), {color: ice, w: 0.032, under: 0.6}, c.ink);
  const rt = right(c), s = n[0] * rt[0] + n[1] * rt[1] >= 0 ? 1 : -1, m = add(P(mix(r1, r0, 0.5)), n, s * (0.42 + 0.35 * Math.abs(n[0] * rt[0] + n[1] * rt[1])));
  if (a.number !== false && c.since > 0.15) figure(g, c, L, 'm', m, a.size ?? 0.38);
});
/** floor round a player that belongs to him: a disc as wide as the way of the nearest defender, cut by the lines of the court, one thin ring per metre. The defender
 *  stands on its edge and pushes it in */
const disc = (g: G, c: FloorCtx, o: V2, r: number, color: string, on: number) => {
  const R = r * easeOut(on);
  if (R < 0.45) return;
  const A = g.globalAlpha, k = smooth(0.45, 1.1, r);
  g.save();
  g.globalAlpha = A * k;
  g.beginPath();
  g.rect(-7.5, 0, 15, 14);
  g.clip();
  const gr = (h: string, a: number, b: number) => { const q = g.createRadialGradient(o[0], o[1], R * 0.2, o[0], o[1], R); q.addColorStop(0, tint(h, a)); q.addColorStop(0.7, tint(h, mix(a, b, 0.45))); q.addColorStop(1, tint(h, b)); return q; };
  if (c.ink < 0.5) { g.fillStyle = gr('#000000', 0.12, 0.3); g.fill(arc(o[0], o[1], R)); }
  g.fillStyle = gr(color, 0.2, 0.5);
  g.fill(arc(o[0], o[1], R));
  for (let m = 1; m < R - 0.25; m++) beam(g, arc(o[0], o[1], m), {color, w: 0.013, a: 0.4, glow: 0.2, under: 0}, c.ink);
  beam(g, arc(o[0], o[1], R), {color, w: 0.05, a: 0.95}, c.ink);
  g.restore();
};
/** {id, by?, ring?: true = his ring as well}: how much floor he has: nobody of the defence (or not the named defender) is inside the disc; live */
registerPainter('room', (g, c, a) => {
  const o = c.foot(a.id), L = a.by ? dist(c.foot(a.by), o) : Math.min(...others(c, 'X').map((q) => dist(q.p, o)));
  disc(g, c, o, L - 0.5, col(c, a, 'attack'), c.since / (a.draw ?? 0.6));
  if (a.ring) mark(g, c, a.id, 'open', easeOut(c.since / D));
});
/** {d, o, from, n?, size?, tail?, number?, room?, side?: 1 | -1 = right or left of the way as the camera sees it, u?: place along the way from the receiver, 0..1, open?: false = no ring
 *  at the receiver, 'still' = it is there already}: ONE rotation as a coach counts it. The order number runs with the defender, behind him lies the way he has run, in front of
 *  him one bar per metre that is still missing, and the metres, live. The bars lie still on the wood (a ruler from the receiver): he eats them up. room = the disc of the
 *  floor that belongs to the receiver shrinks with it. {d, o} without n = a plain distance with strong bars. at: [x, y] = the figure stands still on this place (a generator
 *  looks for it with the real camera) */
registerPainter('chase', (g, c, a) => {
  const d = c.foot(a.d), o = c.foot(a.o), L = dist(d, o), th = ang(d, o), on = easeOut(c.since / D), ice = col(c, a, 'defence'), rt = right(c), dn = down(c), size = a.size ?? 0.5;
  const P = (r: number): V2 => [o[0] - Math.cos(th) * r, o[1] - Math.sin(th) * r], r0 = 0.66, r1 = L - 0.62, w = a.w ?? 0.1;
  if (a.room) disc(g, c, o, L - 0.5, c.pal.attack, a.room === 'still' ? 1 : c.since / 0.6);
  if (a.from !== undefined) { const p = groundPath(c.anim, a.d, Math.max(c.mark(a.from), c.t - (a.tail ?? 1.4)), Math.max(c.mark(a.from) + 0.02, c.t)); if (lengthOf(p) > 0.5) beam(g, poly(p), {color: ice, w: 0.045, a: 0.5 * on, fade: {a: p[0], b: p[p.length - 1], lo: 0.05}}, c.ink); }
  if (a.open !== false) mark(g, c, a.o, 'open', a.open === 'still' ? 1 : on);
  mark(g, c, a.d, 'helper', on);
  let n: V2 = [-Math.sin(th), Math.cos(th)];
  if ((n[0] * rt[0] + n[1] * rt[1] >= 0 ? 1 : -1) !== (a.side ?? 1)) n = [-n[0], -n[1]];
  const near = smooth(1.35, 1.75, L), A = g.globalAlpha, wide = Math.abs(n[0] * rt[0] + n[1] * rt[1]);
  g.globalAlpha = A * near;
  if (r1 - r0 > 0.06) beam(g, edges([P(r0), P(mix(r0, r1, on))], false), {color: ice, w, core: false}, c.ink);      // one soft bed under all bars
  for (let k = 0; k < 9; k++) { const x0 = Math.max(r0, k + 0.07), x1 = Math.min(r1, k + 0.93), u = clamp(on * (r1 + 1) - k); if (x1 - x0 > 0.06 && u > 0) beam(g, edges([P(x0), P(mix(x0, x1, u))], false), {color: ice, w, cap: 'butt', glow: 0, under: 0}, c.ink); }
  // `at` = one place on the floor for the whole life of the figure: it stands still while it counts, also when he has arrived
  if (a.at) g.globalAlpha = A;
  if (a.number !== false && c.since > 0.12) figure(g, c, L, 'm', a.at ?? add(P(mix(r0, Math.max(r0, r1), a.u ?? 0.5)), n, size * 0.62 + 0.2 + size * 0.85 * wide), size);
  g.globalAlpha = A;
  // the order number: behind him seen from the receiver, but on the side of the camera, so that neither his body nor the bars cover it
  if (a.n) { const v: V2 = [-Math.cos(th) + 0.8 * dn[0], -Math.sin(th) + 0.8 * dn[1]], l = Math.hypot(v[0], v[1]), q = l > 0.35 ? add(d, [v[0] / l, v[1] / l], 0.98) : add(d, rt, -0.98 * (a.side ?? 1)); badge(g, String(a.n), q[0], q[1], (a.r ?? 0.34) * easeLock(clamp(c.since / 0.3)), ice, c.yaw, c.ink); }
});
/** {ids?, numbers?}: hull and distances of the attackers */
registerPainter('spacingGrid', (g, c, a) => {
  const ids = (a.ids ?? Object.keys(c.anim.players).filter((i) => team(i) === 'O')) as string[], P = ids.map((i) => c.foot(i)), H = hull(P), m = centre(H), on = easeOut(c.since / 0.5), color = col(c, a, 'space');
  if (H.length < 3) return;
  wash(g, edges(H), color, m, H[0], 0.05, 0.12, c.ink);
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const hi = H.indexOf(P[i]), hj = H.indexOf(P[j]), edge = hi >= 0 && hj >= 0 && (Math.abs(hi - hj) === 1 || Math.abs(hi - hj) === H.length - 1); if (!edge) beam(g, edges([P[i], lerp2(P[i], P[j], on)], false), {color, w: 0.014, a: 0.3, glow: 0.3, under: 0.3, dash: [0.1, 0.14]}, c.ink); }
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
  beam(g, edges([base, tip], false), {color: gold, w: 0.075, fade: {a: p, b: HOOP, lo: 0.45}}, c.ink);
  if (on > 0.98) head(g, lerp2(HOOP, p, 0.36 / (dist(p, HOOP) || 1)), dir, 0.34, {color: gold}, c.ink);
  const u = (c.since % 0.9) / 0.9, L = dist(base, HOOP);
  if (c.since > D) beam(g, edges([lerp2(base, HOOP, clamp(u - 0.12)), lerp2(base, HOOP, u)], false), {color: blend(gold, '#FFFFFF', 0.5), w: 0.11, a: Math.sin(Math.PI * u) * clamp(L / 2)}, c.ink);
  if (far > 0.7 && l.u >= 0.02) beam(g, edges([lerp2(d, back, 0.5 / far), lerp2(d, back, mix(0.5 / far, 1, on))], false), {color: c.pal.defence, w: 0.034, dash: [0.12, 0.13]}, c.ink);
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
/** {att: [ids], def: [ids]}: who can take whom; the attacker nobody can take lights up */
registerPainter('superiority', (g, c, a) => {
  const O = (a.att as string[]).map((id) => ({id, p: c.foot(id)})), X = (a.def as string[]).map((id) => ({id, p: c.foot(id)})), m = pairs(O, X), on = easeOut(c.since / 0.45);
  const free = m.free.length ? m.free : [], P = O.map((o) => o.p);
  if (P.length > 2) wash(g, edges(hull(P)), c.pal.attack, centre(P), P[0], 0.05, 0.14, c.ink);
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const L = dist(P[i], P[j]); if (L > 1.3) beam(g, edges([lerp2(P[i], P[j], 0.55 / L), lerp2(P[i], P[j], mix(0.55 / L, 1 - 0.55 / L, on))], false), {color: c.pal.attack, w: 0.03, a: 0.75}, c.ink); }
  for (const d of X) { const o = O.find((q) => q.id === m.of[d.id]); if (!o) continue; const L = dist(d.p, o.p); if (L > 1.2) run(g, c, [lerp2(d.p, o.p, 0.55 / L), lerp2(d.p, o.p, 1 - 0.6 / L)], easeOut((c.since - 0.15) / D), {color: c.pal.defence, w: 0.045, dash: [0.22, 0.14]}); }
  O.forEach((o) => mark(g, c, o.id, free.includes(o.id) ? 'open' : 'attacker', clamp(c.since / 0.4 - (free.includes(o.id) ? 0.8 : 0))));
  X.forEach((d) => mark(g, c, d.id, 'defender', clamp(c.since / 0.4)));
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
    if (last && u >= 1) { const v = ((c.since - i * st) % 1.2) / 1.2; beam(g, arc(s.at[0], s.at[1], 0.4 + 0.6 * easeOut(v)), {color: gold, w: 0.03, a: (1 - v) ** 1.5}, c.ink); }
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
    // over the top: the arc is in the air (fx passArc), the floor only shows where it passes
    if (W > 1.3 && o.over) run(g, c, pts, easeOut(u), {color, w: 0.024, a: 0.5, lo: 0.5, dash: [0.12, 0.16], arrow: false, glow: 0.3});
    else if (W > 1.3) run(g, c, pts, easeOut(u), {color, w: take ? mix(0.05, 0.085, L) : 0.05, lo: 0.4, dash: o.kind === 'shot' ? [0.05, 0.16] : undefined});
    const v = easeOut((c.since - 0.12 - i * st - 0.2) / 0.4);
    if (v > 0) {
      pool(g, q[0], q[1], r * 1.6, color, take ? mix(0.25, 0.6, L) : 0.25);
      beam(g, arc(q[0], q[1], r), {color, w: 0.018, a: 0.5, glow: 0.4}, c.ink);
      const a0 = Math.PI / 2 + (c.yaw * Math.PI) / 180;
      beam(g, arc(q[0], q[1], r, a0, a0 + Math.PI * 2 * clamp(o.value) * v), {color, w: take ? mix(0.075, 0.1, L) : 0.075}, c.ink);
    }
    if (take && c.since > lock) { const e = (c.since - lock) / 0.8; if (e < 1) beam(g, arc(q[0], q[1], r + 1.1 * easeOut(e)), {color: gold, w: 0.06 * (1 - e), a: (1 - e) ** 1.4}, c.ink); }
    g.globalAlpha = A;
  }
});
/** {at, text, size?, dx?, dy?}: word or number on the floor (words that need a quiet place: spec.labels, vfx/labels.ts) */
registerPainter('floorWord', (g, c, a) => { const p = pt(c, a.at); floorWord(g, c, a.text, p[0] + (a.dx ?? 0), p[1] + (a.dy ?? 0), a.size ?? 0.42, a.color ?? c.pal[(a.role ?? 'ink') as Role], a.yaw ?? c.yaw, c.ink); });
/** soft light pool or shade around points: {at: [..], r?, role?} */
registerPainter('glow', (g, c, a) => { for (const q of (a.at ?? [a.id]) as any[]) { const p = pt(c, q); pool(g, p[0], p[1], a.r ?? 1.4, col(c, a, 'space'), a.a ?? 0.35); } });
