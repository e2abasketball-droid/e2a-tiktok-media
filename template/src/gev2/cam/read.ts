// E2A Graphics Engine V2.1, cameras: HOW WELL A PICTURE READS, as numbers. Used by the framing (to choose an angle, option `read`) and by the judge of an edit
// (continuity.ts). Everything is measured on the drawn bodies with the camera of the renderer.
import type {Cam3, V3} from './math.ts';
import {clamp, deg, dist, dot, segSeg, sub, unit, viewOf} from './math.ts';
import type {Stage} from './stage.ts';
import {BALL_R, RIM} from './stage.ts';

export type View = ReturnType<typeof viewOf>;
const TAU = 2 * Math.PI;
/** ring (10 points) and the upper half of the net (6 points) */
const RING: V3[] = [...Array.from({length: 10}, (_, i): V3 => [RIM[0] + 0.225 * Math.cos((i / 10) * TAU), RIM[1] + 0.225 * Math.sin((i / 10) * TAU), RIM[2]]), ...Array.from({length: 6}, (_, i): V3 => [RIM[0] + 0.17 * Math.cos((i / 6) * TAU), RIM[1] + 0.17 * Math.sin((i / 6) * TAU), RIM[2] - 0.22])];
/** the frame of the board or its pad stands between the lens and a point (sizes of the basket in Arena.tsx: glass 1.8 x 1.05 m, bars of 5 cm, pad of 9 x 10 cm under it and 40 cm up its sides);
 *  the glass does not hide anything */
export const behindBand = (p: V3, cam: V3): boolean => [1.13, 1.18, 1.23].some((y) => {
  const u = (y - cam[1]) / (p[1] - cam[1]);
  if (!(u > 0 && u < 1)) return false;
  const x = Math.abs(cam[0] + (p[0] - cam[0]) * u), z = cam[2] + (p[2] - cam[2]) * u;
  return x < 0.96 && z > 2.84 && z < 3.95 && (z < 2.95 || z > 3.9 || (x > 0.85 && x < 0.9) || (x > 0.87 && z < 3.27));
});
/** share of ring and net that nobody can see: a body or the frame of the board in front of it, or outside of the picture (0..1) */
export const basketHidden = (s: Stage, t: number, c: Cam3, v: View): number => {
  let n = 0;
  for (const p of RING) {
    const q = v(p), D = dist(c.pos, p);
    if (q.d < 0.15 || q.x < 0 || q.x > 1 || q.y < 0 || q.y > 1 || behindBand(p, c.pos)) { n++; continue; }
    if (s.ids.some((id) => s.capsules(id, t).some(([a, b, r]) => { const [d, u] = segSeg(c.pos, p, a, b); return d < r && u * D < D - 0.02; }))) n++;
  }
  return n / RING.length;
};
/** how much of a real distance on the floor the picture shows: 1 = seen from the side (or from above), 0.2 = seen along its own direction, nobody can read it */
export const readable = (a: V3, b: V3, c: Cam3): number => {
  const L = Math.hypot(a[0] - b[0], a[1] - b[1]);
  if (L < 1e-3) return 1;
  const m: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0], f = unit(sub(m, c.pos)), e: V3 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L, 0], k = dot(e, f);
  return Math.sqrt(Math.max(0, 1 - k * k));
};
/** share of the smaller trunk (head to hips, 46 cm wide) that lies under the other one in the picture */
export const overlap = (s: Stage, a: string, b: string, t: number, v: View, fov: number, asp: number): number => {
  const box = (id: string) => { const q = s.body(id, t), h = v(q.top), k = v(q.hips), c = v(q.chest), w = 0.23 / (2 * Math.max(0.2, c.d) * Math.tan((fov * Math.PI) / 360)) / asp; return {x0: c.x - w, x1: c.x + w, y0: Math.min(h.y, k.y), y1: Math.max(h.y, k.y), d: c.d}; };
  const p = box(a), q = box(b), w = Math.min(p.x1, q.x1) - Math.max(p.x0, q.x0), h = Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0);
  return p.d < 0.2 || q.d < 0.2 || w <= 0 || h <= 0 ? 0 : (w * h) / Math.min((p.x1 - p.x0) * (p.y1 - p.y0), (q.x1 - q.x0) * (q.y1 - q.y0));
};
/** the largest column of bodies: players whose trunks lie on each other by more than `over` (a chain counts) */
export const column = (s: Stage, ids: string[], t: number, v: View, fov: number, asp: number, over = 0.4): string[] => {
  let best: string[] = [];
  for (const id of ids) { const g = [id]; for (let i = 0; i < g.length; i++) for (const x of ids) if (!g.includes(x) && overlap(s, g[i], x, t, v, fov, asp) > over) g.push(x); if (g.length > best.length) best = g; }
  return best;
};
/** a hand of an opponent that lies on the ball in the picture, as large as it would be there, and is far from it in the hall: it looks like a touch. (The hand of the man who guards the
 *  ball is always near it, and a hand far behind is small: neither lies.) */
export const falseTouch = (s: Stage, t: number, v: View, fov: number, asp: number): {id: string; m: number} | null => {
  const h = s.holder(t), b = s.ball(t), q = v(b), r = BALL_R / (2 * Math.max(0.2, q.d) * Math.tan((fov * Math.PI) / 360));
  if (!h || q.d < 0.2) return null;
  for (const id of s.ids) if (s.team(id) !== s.team(h)) for (const p of s.body(id, t).hand) { const z = v(p), m = dist(p, b); if (z.d > 0.2 && m > 0.9 && z.d / q.d > 0.75 && z.d / q.d < 1.33 && Math.hypot((z.x - q.x) * asp, z.y - q.y) < 1.1 * r + 0.07 / (2 * z.d * Math.tan((fov * Math.PI) / 360))) return {id, m}; }
  return null;
};
/** angle between the direction the camera looks and the run of the man who jumps, just before the take-off (0 = seen from straight behind, 90 = from the side); null = he stands */
export const takeOffAngle = (s: Stage, id: string, off: number, c: Cam3): number | null => {
  const p = s.body(id, off - 0.35).hips, q = s.body(id, off + 0.1).hips, run = Math.hypot(q[0] - p[0], q[1] - p[1]);
  if (run < 0.3) return null;
  return deg(Math.acos(clamp(dot(unit([c.target[0] - c.pos[0], c.target[1] - c.pos[1], 0]), [(q[0] - p[0]) / run, (q[1] - p[1]) / run, 0]), -1, 1)));
};
/** a distance between an attacker and his defender that is an argument at this moment: the closeout and the open shooter. When he shoots, the release is the moment that counts */
export const gapsAt = (s: Stage, t: number, far = 1.3): {o: string; d: string; m: number; shot: boolean}[] => s.events().filter((e) => e.type === 'closeout' || e.type === 'open_shooter').flatMap((e) => {
  const o = e.players.find((x) => s.team(x) === 'O'), d = e.players.find((x) => s.team(x) === 'X');
  if (!o || !d) return [];
  const f = s.flights.find((x) => x.type === 'shot' && x.from === o && x.t0 > e.t0 && x.t0 < e.t1 + 0.6), a = f ? f.t0 - 0.35 : e.t0, b = f ? f.t0 + 0.12 : Math.min(e.t1, e.t0 + 1.4);
  if (t < a || t > b || (!f && e.type !== 'closeout')) return [];      // a catch without a shot: only the run of the defender is the lesson
  const p = s.body(o, t).hips, q = s.body(d, t).hips, m = Math.hypot(p[0] - q[0], p[1] - q[1]);
  return m < far ? [] : [{o, d, m, shot: !!f}];
}).filter((x, i, L) => L.findIndex((y) => y.o === x.o && y.d === x.d) === i);
/** price of an angle for the reading (0 = everything can be read): three bodies in one column, trunks of the essential players on each other, the basket hidden while the ball goes in, a
 *  distance seen along its own direction, a take-off from behind */
export const unread = (s: Stage, ids: string[], t: number, c: Cam3, v: View, asp: number): number => {
  let q = 0;
  if (ids.length > 1) {
    const g = column(s, s.ids, t, v, c.fov, asp);
    if (g.length > 2 && g.filter((x) => ids.includes(x)).length > 1) q += 0.5;
    let o = 0, n = 0;
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) { o = Math.max(o, overlap(s, ids[i], ids[j], t, v, c.fov, asp)); n++; }
    if (n) q += 0.6 * o;
  }
  for (const f of s.flights) if (f.type !== 'pass') {
    if (Math.abs(t - f.t1) < 0.18) q += 1.6 * basketHidden(s, t, c, v);
    if (f.type === 'layup' && t > f.t0 - 0.75 && t < f.t0 + 0.05) { const a = takeOffAngle(s, f.from, f.t0 - 0.4, c); if (a !== null && a < 45) q += 1.1 * (1 - a / 45); }
  }
  for (const g of gapsAt(s, t)) if (ids.includes(g.o)) q += (g.shot ? 2.2 : 0.9) * Math.max(0, 0.72 - readable(s.body(g.o, t).hips, s.body(g.d, t).hips, c));
  return q;
};
