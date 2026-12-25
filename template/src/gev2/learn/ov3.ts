// E2A Learn -> Graphics Engine bridge: the 3D telestration of a Learn shot (`shot.ov3`, src/t3d/overlays3d.tsx, zonelinks3d.tsx,
// coverage3d.tsx, telestration3d.tsx) repainted as floor light (floorLayer.ts). One painter `learnOv3` takes the ORIGINAL ov3 item
// in `args.o`, so the props of an episode need no conversion: tools/gev2/learn/bridge.py writes
//   {"painter": "learnOv3", "args": {"o": <ov3 item>}, "clip": [from, to]}
// Times: `from` / `to` of an item are seconds of the SHOT (clip), `t0` / `t1` / `at` inside an item are seconds of the PLAY (as in Tactical3D).
// Positions follow the DRAWN bodies (c.foot), never the raw track: a ring stays under the feet the viewer sees.
// A type without a port is skipped and listed by the bridge (UNSUPPORTED below): add it here, one `case`, same args as the old engine.
import type {FloorCtx, V2} from '../floorLayer';
import {C, label, path, registerPainter, ring, strokeGlow, zone} from '../floorLayer';
import {clamp01} from '../shader';

const GOLD = C.gold, WHITE = C.white, RED = C.red;
const eo = (x: number) => 1 - (1 - clamp01(x)) ** 3;
const sm = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
const isO = (id?: string) => !!id && id.startsWith('O');
/** colour of the old engine: GOLD3 attack, RED3 / white defence; '#C9A24D' (deep gold) reads dark as floor light, so it is lifted */
const col = (v: string | undefined, d: string) => (!v ? d : /^#c9a24d$/i.test(v) ? GOLD : /^#e5483a$|^#ff4d4d$|^#e53935$/i.test(v) ? RED : v);
const at = (c: FloorCtx, id: string, playT?: number): V2 => c.foot(id, playT === undefined ? 0 : playT - c.t);
const sub = (a: V2, b: V2): V2 => [a[0] - b[0], a[1] - b[1]];
const len = (a: V2) => Math.hypot(a[0], a[1]);
const seg = (g: CanvasRenderingContext2D, a: V2, b: V2, w: number, color: string, alpha = 1, glow = 0.6) => {
  g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]);
  const k = g.globalAlpha; g.globalAlpha = k * alpha; strokeGlow(g, {color, width: w, glow}); g.globalAlpha = k;
};
const disc = (g: CanvasRenderingContext2D, p: V2, r: number, color: string, alpha: number) => {
  const k = g.globalAlpha; g.globalAlpha = k * alpha; g.fillStyle = color; g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill(); g.globalAlpha = k;
};
const dashed = (g: CanvasRenderingContext2D, a: V2, b: V2, w: number, color: string, alpha: number, dash = 0.32, gap = 0.2, off = 0) => {
  const k = g.globalAlpha; g.globalAlpha = k * alpha;
  g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]);
  strokeGlow(g, {color, width: w, dash: [dash, gap], dashOffset: off, glow: 0.5});
  g.globalAlpha = k;
};
const hull = (pts: V2[]): V2[] => {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (P.length < 3) return P;
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const q of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of [...P].reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return [...lo.slice(0, -1), ...up.slice(0, -1)];
};
/** route of a player between two play times, sampled on the drawn bodies */
const routeOf = (c: FloorCtx, id: string, t0: number, t1: number, dt = 1 / 15): V2[] => {
  const out: V2[] = [];
  if (t1 <= t0) return out;
  for (let t = t0; t < t1; t += dt) out.push(at(c, id, t));
  out.push(at(c, id, t1));
  return out;
};


/** coverage3d.tsx on the floor canvas: one area per defender = egg around the DRAWN feet, pushed toward the ball, cut by the Voronoi
 *  half-planes against the other defenders (thin gap: five separate areas) and by the court; FULL / ACTIVE (+ activeKeys) / only / vulnerable */
const COV_R: Record<string, Record<string, [number, number]>> = {
  '3-2': {X1: [1.6, 1.4], X2: [1.75, 1.5], X3: [1.75, 1.5], X4: [1.7, 1.6], X5: [1.7, 1.6]},
  '2-3': {X1: [1.75, 1.45], X2: [1.75, 1.45], X3: [1.6, 1.75], X4: [1.6, 1.75], X5: [1.55, 1.45]},
  '1-3-1': {X1: [1.95, 1.3], X2: [1.55, 1.55], X3: [1.55, 1.55], X4: [3.1, 0.85], X5: [1.35, 1.25]},
};
const cutHalf = (P: V2[], n: V2, d: number): V2[] => {             // keep n.p <= d (Sutherland-Hodgman, one plane)
  const out: V2[] = [];
  for (let i = 0; i < P.length; i++) {
    const a = P[i], b = P[(i + 1) % P.length], fa = n[0] * a[0] + n[1] * a[1] - d, fb = n[0] * b[0] + n[1] * b[1] - d;
    if (fa <= 0) out.push(a);
    if (fa * fb < 0) { const u = fa / (fa - fb); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]); }
  }
  return out;
};
const coverage = (g: CanvasRenderingContext2D, c: FloorCtx, o: any, age: number) => {
  const R = COV_R[o.scheme ?? '3-2'] ?? COV_R['3-2'], ids = Object.keys(R), gap = 0.16, dim = o.dim ?? 0.55;
  const F: Record<string, V2> = {}; ids.forEach((id) => { F[id] = at(c, id); });
  const b = c.ball(), bx = b[0], by = b[1];
  let act: Set<string> = new Set(o.active ?? []), prev: Set<string> | null = null, mix = 1;
  if (o.activeKeys?.length) {
    const ks = o.activeKeys as [number, string[]][], fade = o.activeFade ?? 0.3;
    let j = -1; ks.forEach(([s0], i) => { if (age >= s0) j = i; });
    if (j >= 0) { act = new Set(ks[j][1]); if (j > 0) { prev = new Set(ks[j - 1][1]); mix = sm((age - ks[j][0]) / fade); } }
  }
  const isAct = (id: string, S: Set<string>) => o.mode !== 'active' || S.has(id);
  const draw1 = ids.filter((id) => !o.only || o.only.includes(id));
  draw1.forEach((id, i) => {
    const kr = o.reveal ? eo((age - i * o.reveal) / 0.35) : 1;
    if (kr <= 0.003) return;
    const p = F[id], [rx, ry] = R[id], v: V2 = [bx - p[0], by - p[1]], L = Math.max(len(v), 1e-6), sh = Math.min(0.35, L * 0.12);
    const ctr: V2 = [p[0] + v[0] / L * sh, p[1] + v[1] / L * sh];
    let P: V2[] = [];
    for (let a = 0; a < 28; a++) { const th = (a / 28) * Math.PI * 2; P.push([ctr[0] + Math.cos(th) * rx * kr, ctr[1] + Math.sin(th) * ry * kr]); }
    for (const q of ids) {
      if (q === id) continue;
      const Q = F[q], n = sub(Q, p), dn = len(n);
      if (dn < 1e-3) continue;
      const u: V2 = [n[0] / dn, n[1] / dn], m: V2 = [(p[0] + Q[0]) / 2, (p[1] + Q[1]) / 2];
      P = cutHalf(P, u, u[0] * m[0] + u[1] * m[1] - gap / 2);
    }
    P = cutHalf(P, [1, 0], 7.5); P = cutHalf(P, [-1, 0], 7.5); P = cutHalf(P, [0, -1], 0); P = cutHalf(P, [0, 1], 14);
    if (P.length < 3) return;
    const a1 = isAct(id, act) ? 1 : 0, a0 = prev ? (isAct(id, prev) ? 1 : 0) : a1, w = a0 + (a1 - a0) * mix;
    const red = o.vulnerable?.includes(id), color = red ? RED : o.mode === 'active' && w > 0.5 ? GOLD : C.ice;
    const op = o.mode === 'active' ? dim + (1 - dim) * w : 1, fill = o.mode === 'active' ? 0.10 + 0.08 * w : 0.13;
    const k0 = g.globalAlpha; g.globalAlpha = k0 * op;
    zone(g, P, {color, fill: fill * 1.6, width: 0});
    g.beginPath(); P.forEach((q, j) => (j ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath();
    strokeGlow(g, {color, width: 0.055, glow: 0.4});
    g.globalAlpha = k0;
  });
};

export const SUPPORTED = ['coverage', 'marker', 'ring', 'passDash', 'route', 'openSpace', 'zoneLinks', 'covLink', 'floorText', 'groupBand', 'passLane', 'protect',
  'prevMarks', 'screen', 'deny', 'blocked', 'separation', 'activeRing', 'glow', 'defSep', 'closeout', 'sideTint', 'ballTrack', 'spot', 'arrow3d', 'hipMark', 'lockRing', 'trapZone', 'laneDeny', 'respMap', 'shotWindow', 'zoneGrid', 'screenTag', 'wall', 'lane', 'openLane', 'vision'];

const draw = (g: CanvasRenderingContext2D, c: FloorCtx, o: any, age: number) => {
  const t = c.t;                       // play seconds; age = clip seconds since the item started (= o.age of the old engine)
  switch (o.type) {
    case 'coverage': coverage(g, c, o, age); return;
    case 'marker': {
      // identity ring: attack = gold solid ring + soft glow, defence = white ring in 10 segments
      const p = at(c, o.player), att = (o.team ?? (isO(o.player) ? 'attack' : 'defense')) === 'attack';
      const fk: [number, number][] = o.focusKeys ?? [];
      let lv = 0.65;
      for (const [k0, v] of fk) if (age >= k0) lv = v;
      const x = clamp01(age / 0.38), back = 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2;
      const sz = (0.55 + 0.45 * back) * (0.9 + 0.22 * lv), op = 0.35 + 0.65 * lv;
      const k = g.globalAlpha; g.globalAlpha = k * op;
      if (att) ring(g, p[0], p[1], 0.52 * sz, {color: col(o.color, GOLD), width: 0.085 * sz, fill: 0.25, glow: 0.8});
      else for (let s = 0; s < 10; s++) ring(g, p[0], p[1], 0.54 * sz, {color: col(o.color, WHITE), width: 0.06 * sz, glow: 0.4, from: (s / 10) * Math.PI * 2 + 0.06, to: ((s + 1) / 10) * Math.PI * 2 - 0.1});
      const rip = o.ripple !== false ? clamp01(age / 0.65) : 1;
      if (rip < 1) { g.globalAlpha = k * 0.55 * (1 - rip); ring(g, p[0], p[1], 0.58 * sz * (1 + 0.9 * eo(rip)), {color: col(o.color, att ? GOLD : WHITE), width: 0.04, glow: 0}); }
      g.globalAlpha = k;
      return;
    }
    case 'ring': case 'lockRing': case 'hipMark': {
      const p = at(c, o.player), pulse = o.pulse ? 1 + 0.12 * Math.sin(age * 7) : 1;
      const grow = (0.6 + 0.4 * eo(age / 0.3)) * (o.size ?? 1) * pulse;
      ring(g, p[0], p[1], (o.lite ? 0.38 : 0.51) * grow, {color: col(o.color, isO(o.player) ? GOLD : RED), width: (o.lite ? 0.045 : 0.1) * grow, fill: o.lite ? 0.07 : 0.22, glow: 0.8});
      return;
    }
    case 'activeRing': {
      const ks = [...(o.keys ?? [])].sort((x: any, y: any) => x[0] - y[0]);
      ks.forEach(([t0, id]: [number, string], i: number) => {
        const t1 = i + 1 < ks.length ? ks[i + 1][0] : Infinity, f = o.fade ?? 0.3;
        const op = Math.min(sm((t - t0) / f), 1 - sm((t - t1) / f));
        if (op <= 0.004 || !id) return;
        const p = at(c, id), r = o.r ?? 0.55, k = g.globalAlpha; g.globalAlpha = k * op;
        ring(g, p[0], p[1], r, {color: col(o.color, GOLD), width: 0.055, fill: 0.13});
        g.globalAlpha = k;
      });
      return;
    }
    case 'passDash': {
      const hold = o.hold ?? 0.25;
      if (t < o.t0 - 0.02 || t > o.t1 + hold + 0.3) return;
      const A = at(c, o.src, o.t0), B = at(c, o.dst, o.t1), d = sub(B, A), L = len(d) || 1, u: V2 = [d[0] / L, d[1] / L];
      const s0 = 0.45, s1 = L - 0.45, head = s0 + (s1 - s0) * clamp01((t - o.t0) / Math.max(0.05, o.t1 - o.t0));
      const op = 0.9 * (1 - sm((t - o.t1 - hold) / 0.3));
      if (head > s0 + 0.02) dashed(g, [A[0] + u[0] * s0, A[1] + u[1] * s0], [A[0] + u[0] * head, A[1] + u[1] * head], 0.07, col(o.color, WHITE), op);
      return;
    }
    case 'route': {
      const t1 = o.trail ? Math.min(o.t1, t) : o.t1;
      const t0 = o.decay ? Math.max(o.t0, t - o.decay) : o.consume ? Math.max(o.t0, Math.min(t, o.t1)) : o.t0;
      const pts: V2[] = o.pts ?? routeOf(c, o.player, t0, t1);
      if (pts.length < 2) return;
      const u = o.draw ? eo(age / o.draw) : 1, color = col(o.color, isO(o.player) ? GOLD : RED);
      path(g, pts, u, {color, width: o.decay ? (o.width ?? 0.13) * 0.7 : (o.width ?? 0.2) * 0.55, ribbon: !o.decay, arrow: !o.noHead, dash: o.dashed ? [0.35, 0.22] : undefined});
      if (o.label && u > 0.85) {
        const tip = pts[pts.length - 1], k = g.globalAlpha; g.globalAlpha = k * clamp01((u - 0.85) / 0.15);
        label(g, o.label, tip[0] + (o.labelOffset?.[0] ?? 0), tip[1] + (o.labelOffset?.[1] ?? 0), Math.max(o.labelSize ?? 0.5, c.cap(tip)), {color, yaw: o.labelYaw ?? c.yaw});
        g.globalAlpha = k;
      }
      return;
    }
    case 'openSpace': case 'spot': {
      const grow = eo(age / 0.5), r = (o.r ?? 1) * grow, rx = (o.rx ?? o.r ?? 1) * grow, color = col(o.color, GOLD);
      const p: V2 = o.at ?? at(c, o.player);
      const poly: V2[] = Array.from({length: 48}, (_, i) => { const th = (i / 48) * Math.PI * 2, an = o.angle ?? 0, x = Math.cos(th) * rx, y = Math.sin(th) * r;
        return [p[0] + x * Math.cos(an) - y * Math.sin(an), p[1] + x * Math.sin(an) + y * Math.cos(an)]; });
      zone(g, poly, {color, fill: 0.18, hatch: true, width: 0.045});
      return;
    }
    case 'zoneLinks': {
      const color = col(o.color, GOLD), w = o.width ?? 0.075, gap = o.gap ?? 0.5, k = (o.opacity ?? 1) * eo(age / 0.35), grow = eo(age / 0.45);
      const link = (A: V2, B: V2, ww: number, op: number) => {
        const d = sub(B, A), L = len(d);
        if (L < 2 * gap + 0.15) return;
        const u: V2 = [d[0] / L, d[1] / L], h = (L / 2 - gap) * grow, m: V2 = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
        seg(g, [m[0] - u[0] * h, m[1] - u[1] * h], [m[0] + u[0] * h, m[1] + u[1] * h], ww, color, op, 0.4);
      };
      (o.chains ?? []).forEach((ch: string[]) => ch.slice(1).forEach((id, j) => link(at(c, ch[j]), at(c, id), w, 0.92 * k)));
      (o.links2 ?? []).forEach(([p, q]: [string, string]) => link(at(c, p), at(c, q), w * 0.55, 0.42 * k));
      if (o.hull || (o.fill && o.fill.length >= 3)) {
        const ids: string[] = o.fill ?? Array.from(new Set((o.chains ?? []).flat())) as string[];
        const H = o.fill ? ids.map((id) => at(c, id)) : hull(ids.map((id) => at(c, id)));
        if (H.length >= 3) zone(g, H, {color, fill: (o.hull ? o.hullOpacity ?? 0.08 : o.fillOpacity ?? 0.07) * k * 2, width: 0});
      }
      if (o.nodes) for (const id of new Set((o.chains ?? []).flat()) as Set<string>) { const p = at(c, id); ring(g, p[0], p[1], 0.39, {color, width: 0.06, alpha: 0.55 * k, glow: 0}); }
      return;
    }
    case 'covLink': {
      const p = at(c, o.a), q = at(c, o.b), grow = eo(age / 0.35), qq: V2 = [p[0] + (q[0] - p[0]) * grow, p[1] + (q[1] - p[1]) * grow], color = col(o.color, C.ice);
      dashed(g, p, qq, 0.05, color, 0.9, 0.28, 0.2, -age * 0.9);
      disc(g, p, 0.32, color, 0.35); disc(g, qq, 0.32 * grow, color, 0.35);
      return;
    }
    case 'floorText': {
      const base: V2 = o.player ? at(c, o.player) : o.at ?? [0, 5];
      const p: V2 = [base[0] + (o.offset?.[0] ?? 0), base[1] + (o.offset?.[1] ?? 0)];
      const k = g.globalAlpha; g.globalAlpha = k * eo(age / 0.35);
      label(g, o.text, p[0], p[1], (o.size ?? 0.9) * (0.92 + 0.08 * eo(age / 0.3)) * 0.86, {color: col(o.color, GOLD), yaw: o.yaw ?? c.yaw});
      g.globalAlpha = k;
      return;
    }
    case 'groupBand': {
      const k = (o.opacity ?? 0.2) * eo(age / 0.35), w = o.w ?? 1.25, P: V2[] = (o.ids ?? []).map((id: string) => at(c, id)), color = col(o.color, GOLD);
      const a0 = g.globalAlpha; g.globalAlpha = a0 * k * 1.6;
      g.beginPath(); P.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])));
      g.strokeStyle = color; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
      if (P.length === 1) disc(g, P[0], w / 2, color, 1);
      g.globalAlpha = a0;
      return;
    }
    case 'protect': {
      const k = (o.opacity ?? 1) * eo(age / 0.4), color = col(o.color, GOLD);
      if (o.ids?.length) {
        const P: V2[] = o.ids.map((id: string) => at(c, id)), m: V2 = [P.reduce((s, q) => s + q[0], 0) / P.length, P.reduce((s, q) => s + q[1], 0) / P.length], r = o.r ?? 1.3;
        disc(g, m, r, color, 0.17 * k); disc(g, m, r * 0.6, color, 0.12 * k); ring(g, m[0], m[1], r - 0.03, {color, width: 0.06, alpha: 0.75 * k, glow: 0.4});
      }
      if (o.rim !== false) { const R = o.rimR ?? 1.4; disc(g, [0, 1.575], R - 0.07, color, 0.15 * k); ring(g, 0, 1.575, R - 0.035, {color, width: 0.07, alpha: 0.85 * k, glow: 0.4}); }
      return;
    }
    case 'prevMarks': {
      const k = Math.min(sm((t - o.at) / 0.15), 1 - sm((t - o.t1) / 0.35)), color = col(o.color, WHITE);
      if (k <= 0.004 || t < o.at - 0.02) return;
      for (const id of o.ids ?? []) {
        const A = at(c, id, o.at), B = at(c, id);
        ring(g, A[0], A[1], 0.335, {color, width: 0.07, alpha: 0.55 * k, glow: 0}); disc(g, A, 0.3, color, 0.1 * k);
        if (o.arrows === false) continue;
        const d = sub(B, A), L = len(d);
        if (L < (o.minMove ?? 0.45) || L - 0.92 < 0.12) continue;
        const u: V2 = [d[0] / L, d[1] / L];
        const a0 = g.globalAlpha; g.globalAlpha = a0 * 0.8 * k;
        path(g, [[A[0] + u[0] * 0.42, A[1] + u[1] * 0.42], [A[0] + u[0] * (L - 0.26), A[1] + u[1] * (L - 0.26)]], 1, {color, width: 0.06, glow: 0});
        g.globalAlpha = a0;
      }
      return;
    }
    case 'screenTag': {
      // telestration3d.tsx screenTag as floor light: drawn where the screen WAS set (plantAt, play seconds), bar + pad + arrow to the
      // defender, one pulse ring at the plant, numbered disc beside the screener, optional label (E2AL-027 port)
      const since = t - o.plantAt;
      if (since < -1e-6) return;
      const pop = eo(Math.max(since / 0.3, Math.min(1, age / 0.35)));
      const me = at(c, o.player, o.plantAt), vs = at(c, o.vs, o.plantAt), L = len(sub(vs, me)) || 1;
      const n: V2 = [(vs[0] - me[0]) / L, (vs[1] - me[1]) / L], sd: V2 = [-n[1], n[0]];
      const cb: V2 = [me[0] + n[0] * 0.18, me[1] + n[1] * 0.18], hw = 0.62 * pop;
      disc(g, me, 0.55 * pop, GOLD, 0.16);
      seg(g, [cb[0] - sd[0] * hw, cb[1] - sd[1] * hw], [cb[0] + sd[0] * hw, cb[1] + sd[1] * hw], 0.14, GOLD, 0.95, 1.0);
      const q = (a: number, b: number): V2 => [cb[0] + n[0] * a + sd[0] * b, cb[1] + n[1] * a + sd[1] * b];
      const k = g.globalAlpha; g.globalAlpha = k * 0.95; g.fillStyle = GOLD; g.beginPath();
      const p0 = q(0.14, -0.2 * pop), p1 = q(0.14, 0.2 * pop), p2 = q(0.14 + 0.48 * pop, 0);
      g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.lineTo(p2[0], p2[1]); g.closePath(); g.fill(); g.globalAlpha = k;
      const pu = clamp01(since / 0.5);
      if (pu < 1) ring(g, me[0], me[1], 0.4 + 1.1 * eo(pu), {color: GOLD, width: 0.06, glow: 0.6});
      const nc: V2 = [me[0] - sd[0] * 0.95, me[1] - sd[1] * 0.95];
      disc(g, nc, 0.27 * pop, GOLD, 0.97);
      label(g, String(o.n), nc[0], nc[1] - 0.15 * pop, 0.3 * pop, {color: C.navy, yaw: c.yaw, align: 'center'});
      if (o.label) {
        const off: V2 = o.labelOffset ?? [0, 0];
        label(g, o.label, me[0] + off[0], me[1] + off[1], (o.size ?? 0.42) * pop, {color: GOLD, yaw: o.yaw ?? c.yaw, align: 'center'});
      }
      return;
    }
    case 'wall': {
      // overlays3d.tsx Wall3D (a translucent vertical wall along a chain of players) as floor light: a glowing band on the floor
      // between the drawn feet, drawn along the chain (draw), with a soft fill on both sides; pass/open/shatter holes not ported
      const pts: V2[] = (o.chain as string[]).map((id) => at(c, id)), color = col(o.color, C.ice);
      const prog = o.draw ? eo(age / o.draw) : 1, rise = o.rise ? eo(age / o.rise) : 1, op = Math.min(1, (o.opacity ?? 1) * 3.2);
      const k = g.globalAlpha; g.globalAlpha = k * op * rise;
      path(g, pts, prog, {color, width: 0.34, head: 0});
      path(g, pts, prog, {color: WHITE, width: 0.05, head: 0});
      g.globalAlpha = k;
      return;
    }
    case 'lane': {
      // rules3d.tsx 'lane' (E2AL-048 3-sec / paint cues): the FIBA restricted lane tinted, edge stroked
      const color = col(o.color, RED), hw = 2.45, ft = 5.8, k = eo(age / 0.35);
      const P: V2[] = [[hw, 0], [hw, ft], [-hw, ft], [-hw, 0]];
      const a0 = g.globalAlpha; g.globalAlpha = a0 * k;
      zone(g, P, {color, fill: (o.opacity ?? 0.18) * 1.4, width: 0});
      g.beginPath(); g.moveTo(hw, 0); g.lineTo(hw, ft); g.lineTo(-hw, ft); g.lineTo(-hw, 0);
      strokeGlow(g, {color, width: 0.12, glow: 0.5});
      g.globalAlpha = a0;
      return;
    }
    case 'openLane': {
      // telestration3d-bp.tsx 'openLane': a tapered corridor from a player (gap) to a target, edges, running chevrons
      const color = col(o.color, GOLD), tg: V2 = typeof o.target === 'string' ? at(c, o.target) : o.target ?? [0, 1.575];
      const base: V2 = typeof o.anchor === 'string' ? at(c, o.anchor) : o.anchor, d = sub(tg, base), L = len(d);
      if (L < 0.6) return;
      const u: V2 = [d[0] / L, d[1] / L], n: V2 = [-u[1], u[0]], g0 = typeof o.anchor === 'string' ? (o.gap ?? 0.45) : 0;
      const s0: V2 = [base[0] + u[0] * g0, base[1] + u[1] * g0], grow = o.draw ? eo(age / o.draw) : 1;
      const s1: V2 = [s0[0] + (tg[0] - s0[0]) * grow, s0[1] + (tg[1] - s0[1]) * grow];
      const w0 = o.width ?? 1.5, w1 = (o.tip ?? 0.7) * grow + w0 * (1 - grow);
      const quad = (wa: number, wb: number): V2[] => [[s0[0] + n[0] * wa / 2, s0[1] + n[1] * wa / 2], [s1[0] + n[0] * wb / 2, s1[1] + n[1] * wb / 2],
        [s1[0] - n[0] * wb / 2, s1[1] - n[1] * wb / 2], [s0[0] - n[0] * wa / 2, s0[1] - n[1] * wa / 2]];
      zone(g, quad(w0 * 1.25, w1 * 1.25), {color, fill: 0.16, width: 0});
      zone(g, quad(w0, w1), {color, fill: 0.3, width: 0});
      seg(g, [s0[0] + n[0] * w0 / 2, s0[1] + n[1] * w0 / 2], [s1[0] + n[0] * w1 / 2, s1[1] + n[1] * w1 / 2], 0.05, color, 0.85, 0.4);
      seg(g, [s0[0] - n[0] * w0 / 2, s0[1] - n[1] * w0 / 2], [s1[0] - n[0] * w1 / 2, s1[1] - n[1] * w1 / 2], 0.05, color, 0.85, 0.4);
      if (o.chevrons !== false && grow > 0.6) {
        const run = (age * 1.6) % 1;
        for (let q = 0; q < 3; q++) {
          const ph = (run + q / 3) % 1, uu = ph * grow, m: V2 = [s0[0] + (tg[0] - s0[0]) * uu, s0[1] + (tg[1] - s0[1]) * uu], cw = 0.32;
          const k0 = g.globalAlpha; g.globalAlpha = k0 * 0.7 * Math.sin(Math.PI * ph);
          path(g, [[m[0] + n[0] * cw - u[0] * 0.22, m[1] + n[1] * cw - u[1] * 0.22], m, [m[0] - n[0] * cw - u[0] * 0.22, m[1] - n[1] * cw - u[1] * 0.22]], 1, {color: WHITE, width: 0.07});
          g.globalAlpha = k0;
        }
      }
      return;
    }
    case 'vision': {
      // telestration3d-bp.tsx 'vision': sight lines defender -> ball (white) and defender -> man (coral), arc between them
      // (gold, red when the split is too wide to see both)
      const dp = at(c, o.player), b = c.ball(), m = at(c, o.man), toB = Math.atan2(b[1] - dp[1], b[0] - dp[0]), toM = Math.atan2(m[1] - dp[1], m[0] - dp[0]);
      let diff = toM - toB;
      while (diff > Math.PI) diff -= 2 * Math.PI;
      while (diff < -Math.PI) diff += 2 * Math.PI;
      const conflict = clamp01((Math.abs(diff) * 57.3 - (o.split ?? 110) + 15) / 30), Lm = o.len ?? 2.6, grow = eo(age / 0.4), CORAL = '#FF7A5C';
      const beam = (ang: number, l: number, color: string) => {
        const tip: V2 = [dp[0] + Math.cos(ang) * l * grow, dp[1] + Math.sin(ang) * l * grow], nn: V2 = [-Math.sin(ang), Math.cos(ang)];
        zone(g, [[dp[0] + nn[0] * 0.05, dp[1] + nn[1] * 0.05], [tip[0] + nn[0] * 0.42, tip[1] + nn[1] * 0.42], [tip[0] - nn[0] * 0.42, tip[1] - nn[1] * 0.42], [dp[0] - nn[0] * 0.05, dp[1] - nn[1] * 0.05]], {color, fill: 0.4, width: 0});
        seg(g, dp, tip, 0.1, color, 0.95, 0.4);
      };
      beam(toB, Math.min(Lm, Math.hypot(b[0] - dp[0], b[1] - dp[1])), WHITE);
      beam(toM, Math.min(Lm, Math.hypot(m[0] - dp[0], m[1] - dp[1])), CORAL);
      const arcCol = conflict > 0.5 ? RED : GOLD, pulse = conflict > 0.5 ? 0.75 + 0.25 * Math.sin(age * 9) : 1, a0 = diff >= 0 ? toB : toM;
      const k0 = g.globalAlpha; g.globalAlpha = k0 * pulse * grow;
      g.beginPath(); g.arc(dp[0], dp[1], 0.9, a0, a0 + Math.abs(diff) * grow);
      strokeGlow(g, {color: arcCol, width: 0.2, glow: 0.5});
      g.globalAlpha = k0 * 0.3 * pulse * grow; g.fillStyle = arcCol;
      g.beginPath(); g.moveTo(dp[0], dp[1]); g.arc(dp[0], dp[1], 0.82, a0, a0 + Math.abs(diff) * grow); g.closePath(); g.fill();
      g.globalAlpha = k0;
      return;
    }
    case 'passLane': {
      const s = at(c, o.src), e: V2 = typeof o.dst === 'string' ? at(c, o.dst) : o.dst, w = o.w ?? 1, color = col(o.color, WHITE);
      path(g, [s, e], eo(age / 0.45), {color, width: 0.09 * w, ribbon: true, dash: [0.35, 0.22], dashOffset: -age * 0.9});
      return;
    }
    case 'screen': {
      const p: V2 = o.at ?? at(c, o.player), f = o.facing ?? 0, pop = eo(age / 0.35), n: V2 = [Math.cos(f), Math.sin(f)], sd: V2 = [-n[1], n[0]];
      const b0: V2 = [p[0] + n[0] * 0.36, p[1] + n[1] * 0.36], hw = (o.flat ? 0.5 : 0.75) * pop;
      seg(g, [b0[0] - sd[0] * hw, b0[1] - sd[1] * hw], [b0[0] + sd[0] * hw, b0[1] + sd[1] * hw], 0.12, GOLD, 0.95, 1.1);
      if (o.flat) seg(g, p, b0, 0.05, GOLD, 0.7, 0);
      return;
    }
    case 'deny': {
      const p = at(c, o.player), dir = Math.atan2(o.toward[1] - p[1], o.toward[0] - p[0]), R = Math.min(2.4, len(sub(o.toward, p))) * eo(age / 0.45);
      const a0 = g.globalAlpha; g.globalAlpha = a0 * 0.38; g.fillStyle = col(o.color, RED);
      g.beginPath(); g.moveTo(p[0], p[1]); g.arc(p[0], p[1], R, dir - 0.45, dir + 0.45); g.closePath(); g.fill(); g.globalAlpha = a0;
      return;
    }
    case 'blocked': {
      const s = 0.35 * eo(age / 0.3), q: V2 = o.at, color = col(o.color, RED);
      seg(g, [q[0] - s, q[1] - s], [q[0] + s, q[1] + s], 0.12, color, 1, 0.4); seg(g, [q[0] - s, q[1] + s], [q[0] + s, q[1] - s], 0.12, color, 1, 0.4);
      return;
    }
    case 'separation': case 'defSep': {
      const pa = at(c, o.a ?? o.off ?? o.attacker), pb = at(c, o.b ?? o.def ?? o.defender);
      if (!pa || !pb) return;
      const u = eo(age / 0.4), m: V2 = [(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2], A: V2 = [m[0] + (pa[0] - m[0]) * u, m[1] + (pa[1] - m[1]) * u], B: V2 = [m[0] + (pb[0] - m[0]) * u, m[1] + (pb[1] - m[1]) * u];
      const color = col(o.color, GOLD), d = sub(pb, pa), L = len(d) || 1, n: V2 = [-d[1] / L, d[0] / L];
      seg(g, A, B, 0.08, color, 0.95, 0.6);
      for (const q of [A, B]) seg(g, [q[0] + n[0] * 0.3, q[1] + n[1] * 0.3], [q[0] - n[0] * 0.3, q[1] - n[1] * 0.3], 0.08, color, 0.95, 0);
      if (o.label) label(g, o.label, m[0] + n[0] * 0.8, m[1] + n[1] * 0.8, Math.max(0.45, c.cap(m)), {color, yaw: c.yaw});
      return;
    }
    case 'closeout': {
      if (o.id && o.t0 !== undefined && o.t1 !== undefined) {
        // E2AL-020 (coverage3d.tsx CloseoutOv port): the defender's REAL route t0 -> t1 on the drawn body, travelled part gold, the rest
        // faint; destination ring, coral + soft disc once the ball is released before he arrives (late); length in metres beside the route
        const pts = routeOf(c, o.id, o.t0, o.t1), n = pts.length;
        if (n < 2) return;
        const u = clamp01((t - o.t0) / Math.max(0.01, o.t1 - o.t0)), drawn = eo(age / 0.3), k0 = g.globalAlpha;
        const poly = (a: V2[], w: number, color: string, alpha: number) => { if (a.length < 2) return; g.globalAlpha = k0 * alpha; g.beginPath(); a.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); strokeGlow(g, {color, width: w, glow: 0.4}); g.globalAlpha = k0; };
        const cut = Math.max(1, Math.round(u * (n - 1)));
        poly(pts.slice(0, Math.max(2, Math.round(drawn * n))), 0.05, '#F4EBDD', 0.55);
        if (u > 0) poly(pts.slice(0, cut + 1), 0.09, GOLD, 0.95);
        const dst = pts[n - 1], late = o.late !== undefined && t >= o.late;
        ring(g, dst[0], dst[1], 0.42, {color: late ? RED : GOLD, width: 0.05, alpha: 0.95 * drawn, glow: 0.5});
        if (late) disc(g, dst, 0.85 * (1 + 0.2 * Math.sin(Math.PI * clamp01((t - o.late) / 0.4))), RED, 0.3);
        if (o.label !== false) {
          // length of the AUTHORED route (play track, as the old engine and the validators measure it): the narration quotes it
          const tr: number[][] = (c.play as any)?.tracks?.[o.id] ?? [];
          const pos = (tt: number): V2 => { let j = 0; while (j < tr.length - 2 && tr[j + 1][0] < tt) j++; const A = tr[j], B = tr[Math.min(j + 1, tr.length - 1)], w = B[0] > A[0] ? clamp01((tt - A[0]) / (B[0] - A[0])) : 0; return [A[1] + (B[1] - A[1]) * w, A[2] + (B[2] - A[2]) * w]; };
          let L = 0;
          if (tr.length > 1) { let prev = pos(o.t0); for (let tt = o.t0 + 1 / 30; tt <= o.t1 + 1e-6; tt += 1 / 30) { const q = pos(tt); L += len(sub(q, prev)); prev = q; } }
          else for (let j = 1; j < n; j++) L += len(sub(pts[j], pts[j - 1]));
          const mid = pts[Math.floor(n / 2)];
          label(g, `${L.toFixed(1)} m`, mid[0], mid[1] + 0.75, Math.max(0.42, c.cap(mid)), {color: WHITE, yaw: c.yaw});
        }
        return;
      }
      const p = at(c, o.defender ?? o.player), q = at(c, o.shooter ?? o.target ?? o.to);
      if (p && q) path(g, [p, q], eo(age / 0.4), {color: col(o.color, WHITE), width: 0.08, ribbon: true});
      return;
    }
    case 'glow': {
      const p: V2 = o.player ? at(c, o.player) : o.at ?? [0, 1.575];
      ring(g, p[0], p[1], o.r ?? 0.8, {color: col(o.color, GOLD), width: 0.05, fill: 0.35, glow: 1.2});
      return;
    }
    case 'sideTint': {
      const k = eo(age / 0.4), s = o.side;
      zone(g, [[0, 0], [7.5 * s, 0], [7.5 * s, 15.5], [0, 15.5]], {color: col(o.color, GOLD), fill: (o.tint ?? 0.07) * k, width: 0});
      if (o.axis !== false) seg(g, [0, 0.05], [0, 15.5], 0.05, WHITE, 0.55 * k, 0);
      return;
    }
    case 'ballTrack': {
      for (const [t0, t1] of o.passes ?? []) {
        if (t < t0 - 0.01 || t > t1 + 0.25) continue;
        const b = c.ball(), op = 1 - sm((t - t1) / 0.2);
        ring(g, b[0], b[1], 0.23, {color: col(o.color, WHITE), width: 0.06, alpha: 0.9 * op, glow: 0});
      }
      return;
    }
    case 'arrow3d': {
      const s: V2 = o.from && typeof o.from !== 'string' ? o.from : at(c, o.from ?? o.player), e: V2 = typeof o.to === 'string' ? at(c, o.to) : o.to;
      if (e) path(g, [s, e], eo(age / 0.4), {color: col(o.color, GOLD), width: 0.1});
      return;
    }
    // ---- zone-defence teaching overlays of src/t3d/resp3d.tsx (E2AL-013/014 1-3-1, 1-3-1 Explained), ported by the E2AL-013 thread
    case 'trapZone': {
      // a padded, smoothed hull of the ball handler + the trappers (moves with them), red rings under the trappers, white under the ball
      const on = o.on ?? -1e9;
      if (t < on - 1e-6) return;
      const k = eo((t - on) / 0.3) * eo(age / 0.25) * (o.fadeAt != null ? 1 - eo((t - o.fadeAt) / 0.35) : 1);
      if (k <= 0.004) return;
      const color = col(o.color, RED), B = at(c, o.ball), Ds: V2[] = (o.defenders ?? []).map((id: string) => at(c, id)), pad = o.pad ?? 0.75;
      const pts: V2[] = [];
      [B, ...Ds].forEach((p) => { for (let q = 0; q < 16; q++) { const th = (q / 16) * Math.PI * 2; pts.push([p[0] + Math.cos(th) * pad, p[1] + Math.sin(th) * pad]); } });
      let h = hull(pts);
      for (let it = 0; it < 2; it++) { const n: V2[] = []; h.forEach((a, i) => { const b = h[(i + 1) % h.length]; n.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); }); h = n; }
      const a0 = g.globalAlpha; g.globalAlpha = a0 * k;
      zone(g, h, {color, fill: 0.26, width: 0.08});
      Ds.forEach((p) => ring(g, p[0], p[1], 0.47, {color, width: 0.1, glow: 0.6}));
      if (o.marker !== false) ring(g, B[0], B[1], 0.335, {color: WHITE, width: 0.07, alpha: 0.9, glow: 0});
      g.globalAlpha = a0;
      return;
    }
    case 'laneDeny': {
      // thin white dashed lanes from the ball handler to possible receivers; a red X marker where a defender contests the lane
      const s = at(c, o.src), color = col(o.color, WHITE), st = o.stagger ?? 0.18;
      (o.lanes ?? []).forEach((ln: any, j: number) => {
        const grow = eo((age - st * j) / 0.4);
        if (grow <= 0.004) return;
        const e: V2 = typeof ln.to === 'string' ? at(c, ln.to) : ln.to, d = sub(e, s), L = len(d) || 1, u: V2 = [d[0] / L, d[1] / L];
        const a0: V2 = [s[0] + u[0] * 0.55, s[1] + u[1] * 0.55], a1: V2 = [e[0] - u[0] * 0.55, e[1] - u[1] * 0.55];
        dashed(g, a0, [a0[0] + (a1[0] - a0[0]) * grow, a0[1] + (a1[1] - a0[1]) * grow], 0.06, color, 0.55, 0.3, 0.22);
        if (!ln.by || grow <= 0.9) return;
        const p = at(c, ln.by), f = Math.max(0.08, Math.min(0.92, ((p[0] - s[0]) * u[0] + (p[1] - s[1]) * u[1]) / L)), q: V2 = [s[0] + d[0] * f, s[1] + d[1] * f];
        if (len(sub(p, q)) > (ln.reach ?? 1.4)) return;
        const km = eo((age - st * j - 0.4) / 0.25);
        disc(g, q, 0.27, RED, 0.9 * km);
        seg(g, [q[0] - 0.15, q[1] - 0.15], [q[0] + 0.15, q[1] + 0.15], 0.06, WHITE, 0.95 * km, 0);
        seg(g, [q[0] - 0.15, q[1] + 0.15], [q[0] + 0.15, q[1] - 0.15], 0.06, WHITE, 0.95 * km, 0);
      });
      return;
    }
    case 'respMap': {
      // one translucent rounded area per defender (fixed `rect` [cx, cy, w, h] or `follow` the player), popping in one by one, plated label
      const gdim = o.dimAt != null ? 1 - (1 - (o.dimTo ?? 0.35)) * eo((age - o.dimAt) / 0.4) : 1;
      (o.zones ?? []).forEach((z: any) => {
        const k = eo((age - (z.at ?? 0)) / 0.4) * (z.out != null ? 1 - eo((age - z.out) / 0.35) : 1) * gdim * (z.dim ?? 1);
        if (k <= 0.004) return;
        const color = col(z.color, '#5FC8F0'), pp: V2 = z.player ? at(c, z.player) : [0, 0];
        let cx: number, cy: number, w: number, h: number;
        if (z.rect && !z.follow) [cx, cy, w, h] = z.rect;
        else { cx = pp[0] + (z.offset?.[0] ?? 0); cy = pp[1] + (z.offset?.[1] ?? 0); w = z.w ?? 3; h = z.h ?? 2.4; }
        const pop = 0.9 + 0.1 * eo((age - (z.at ?? 0)) / 0.35); w *= pop; h *= pop;
        const R = Math.min(z.band ? Math.min(w, h) / 2 : z.radius ?? 0.45, w / 2, h / 2), shape: V2[] = [];
        for (const [x, y, a0] of [[cx + w / 2 - R, cy + h / 2 - R, 0], [cx - w / 2 + R, cy + h / 2 - R, 90], [cx - w / 2 + R, cy - h / 2 + R, 180], [cx + w / 2 - R, cy - h / 2 + R, 270]])
          for (let q = 0; q <= 6; q++) { const an = ((a0 + 15 * q) * Math.PI) / 180; shape.push([x + Math.cos(an) * R, y + Math.sin(an) * R]); }
        const ka = g.globalAlpha; g.globalAlpha = ka * k;
        zone(g, shape, {color, fill: z.opacity ?? 0.2, width: 0.07});
        for (const m of z.marks ?? []) { disc(g, m, 0.26, color, 0.3); ring(g, m[0], m[1], 0.31, {color, width: 0.1, alpha: 0.95, glow: 0}); }
        (z.arrows ?? []).forEach((e: V2, q: number) => {
          const grow = eo((age - (z.at ?? 0) - 0.35 - 0.2 * q) / 0.5);
          if (grow <= 0) return;
          const d = sub(e, pp), L = len(d) || 1, s0: V2 = [pp[0] + (d[0] / L) * 0.55, pp[1] + (d[1] / L) * 0.55];
          path(g, [s0, [s0[0] + (e[0] - s0[0]) * grow, s0[1] + (e[1] - s0[1]) * grow]], 1, {color, width: 0.08, arrow: grow > 0.95, dash: [0.32, 0.2]});
        });
        if (z.label) {
          const lc: V2 = z.labelAt ?? [cx + (z.labelOffset?.[0] ?? 0), cy + (z.labelOffset?.[1] ?? -(h / 2) + 0.05)];
          g.globalAlpha = ka * Math.min(1, k * 1.2);
          label(g, z.label, lc[0], lc[1], Math.max(z.labelSize ?? 0.55, c.cap(lc)), {color, yaw: o.yaw ?? c.yaw});
        }
        g.globalAlpha = ka;
      });
      return;
    }
    case 'shotWindow': {
      // E2AL-020 (coverage3d.tsx port): ring round the shooter fills from the catch (t0) to the release (t1); a line to the closing
      // defender, gold when he is far, red as he gets within 2.2 m (the "cost" of the late closeout)
      const s = at(c, o.shooter), u = clamp01((t - o.t0) / Math.max(0.01, o.t1 - o.t0)), R = 0.75;
      ring(g, s[0], s[1], R, {color: '#F4EBDD', width: 0.06, alpha: 0.35, glow: 0});
      if (u > 0) ring(g, s[0], s[1], R, {color: GOLD, width: 0.1, glow: 0.6, from: -Math.PI / 2, to: -Math.PI / 2 + u * Math.PI * 2});
      if (o.defender) {
        const d = at(c, o.defender), v = sub(d, s), dd = len(v);
        if (dd > R + 0.1) seg(g, [s[0] + (v[0] * R) / dd, s[1] + (v[1] * R) / dd], d, 0.04, clamp01((2.2 - dd) / 1.2) > 0.5 ? RED : GOLD, 0.8, 0.3);
      }
      return;
    }
    case 'zoneGrid': {
      // src/t3d/zone3d.tsx ZoneGridMorph as floor light: one chamfered area per zone defender (cream edge + navy veil), the SELECTED areas
      // get a live gold edge, warm fill, a fine grid and a soft pulse; areas follow their defender by `follow`, `compress` pulls them to the rim
      const ids = Object.keys(o.areas ?? {}), sel: string[] = o.select ?? [], red = o.tone === 'red';
      const live = age >= (o.selectAt ?? 0), stag = o.stagger ?? 0, fol = o.follow ?? 0.8, dim = o.dim ?? 1;
      const cmp = (o.compress ?? 0) * (o.compressIn ? eo(age / o.compressIn) : 1);
      g.save();
      g.beginPath(); g.rect(-7.45, 0.03, 14.9, 13.94); g.clip();
      ids.forEach((id, i) => {
        const on = live && sel.includes(id);
        if (o.only && !on) return;
        const rv = eo((age - i * stag) / 0.35);
        if (rv <= 0.001) return;
        let [x0, x1, y0, y1] = o.areas[id] as number[];
        let dx = 0, dy = 0;
        if (fol > 0) { const now = at(c, id), b = at(c, id, o.base ?? 0); dx = fol * (now[0] - b[0]); dy = fol * (now[1] - b[1]); }
        let cx = (x0 + x1) / 2 + dx, cy = (y0 + y1) / 2 + dy;
        const hw = ((x1 - x0) / 2) * (1 + Math.min(0.15, Math.abs(dx) * 0.04)), hh = ((y1 - y0) / 2) * (1 + Math.min(0.15, Math.abs(dy) * 0.04));
        cx += (0 - cx) * 0.25 * cmp; cy += (1.575 - cy) * 0.25 * cmp;
        const ch = Math.min(0.45, hw * 0.3, hh * 0.3), m = 0.08;   // chamfer, inner margin (neighbours share an edge)
        const a0 = cx - hw + m, a1 = cx + hw - m, b0 = cy - hh + m, b1 = cy + hh - m;
        const poly: V2[] = [[a0 + ch, b0], [a1 - ch, b0], [a1, b0 + ch], [a1, b1 - ch], [a1 - ch, b1], [a0 + ch, b1], [a0, b1 - ch], [a0, b0 + ch]];
        const k = g.globalAlpha;
        g.globalAlpha = k * rv * (on ? 1 : 0.85 * dim);
        if (on) {
          const pl = 0.85 + 0.15 * Math.sin(age * 4.2);
          zone(g, poly, {color: red ? '#FF6A55' : '#FFC447', fill: 0.2 * pl, width: 0.075, glow: 0.8});
          g.save(); zone(g, poly, {fill: 0, width: 0}); g.clip();
          g.beginPath();
          for (let x = a0; x <= a1; x += 0.6) { g.moveTo(x, b0); g.lineTo(x, b1); }
          for (let y = b0; y <= b1; y += 0.6) { g.moveTo(a0, y); g.lineTo(a1, y); }
          g.globalAlpha = k * rv * 0.22; g.strokeStyle = red ? '#FF6A55' : '#FFC447'; g.lineWidth = 0.025; g.stroke();
          g.restore();
          g.globalAlpha = k * rv;
        } else {
          zone(g, poly, {color: red ? RED : '#13284D', fill: 0.3, width: 0});
          zone(g, poly, {color: red ? RED : '#FFF1D2', fill: 0, width: 0.045, glow: 0.3});
        }
        const txt = o.labels?.[id];
        if (txt && (!o.labelsSelectedOnly || on)) {
          const pos = o.labelPos?.[id] ?? 'c', ly = pos === 'hi' ? b1 - 0.55 : pos === 'lo' ? b0 + 0.55 : (b0 + b1) / 2;
          label(g, txt, (a0 + a1) / 2, ly, o.labelSize ?? 0.42, {color: on ? GOLD : WHITE, yaw: o.labelYaw ?? c.yaw});
        }
        g.globalAlpha = k;
      });
      g.restore();
      return;
    }
    default:
      return;
  }
};

/** {items: [ov3...]}: every item of a shot in ONE floor item (the edit lint counts it as one graphic: identity rings, links and dashes are the
 *  furniture of a Learn shot), each with its own life in clip seconds and the fades of the old engine (fin / fout, 0.25 s); {o: ov3} = one item */
registerPainter('learnOv3', (g, c, a) => {
  const list: any[] = a.items ?? (a.o ? [a.o] : []);
  const base = g.globalAlpha;
  for (const o of list) {
    const from = a.o ? c.clip - c.since : o.from ?? -1e9, to = a.o ? c.clip + c.left : o.to ?? 1e9, age = c.clip - from;
    const fi = o.fin ?? 0.25, fo = o.fout ?? 0.25;
    const k = a.o ? 1 : age < 0 || c.clip > to ? 0 : Math.min(fi > 0 ? eo(age / fi) : 1, fo > 0 ? eo((to - c.clip) / fo) : 1);   // overlays3d.tsx fade()
    if (k <= 0.001) continue;
    g.save();
    g.globalAlpha = base * k;
    draw(g, c, o, age);
    g.restore();
  }
});

