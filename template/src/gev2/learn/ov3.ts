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

export const SUPPORTED = ['marker', 'ring', 'passDash', 'route', 'openSpace', 'zoneLinks', 'covLink', 'floorText', 'groupBand', 'passLane', 'protect',
  'prevMarks', 'screen', 'deny', 'blocked', 'separation', 'activeRing', 'glow', 'defSep', 'closeout', 'sideTint', 'ballTrack', 'spot', 'arrow3d', 'hipMark', 'lockRing', 'zoneGrid'];

const draw = (g: CanvasRenderingContext2D, c: FloorCtx, o: any, age: number) => {
  const t = c.t;                       // play seconds; age = clip seconds since the item started (= o.age of the old engine)
  switch (o.type) {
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

