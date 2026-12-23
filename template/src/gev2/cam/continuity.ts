// E2A Graphics Engine V2.1, cameras: CONTINUITY AND READING. What an edit can lie about although every single camera is "right": the attack turns round
// between two shots, time runs back without a sign, the three bodies that explain the advantage stand in one column, the basket is behind a head when the
// ball goes in, a distance is seen from its own direction (no distance at all), a hand far behind the ball seems to touch it, the man who becomes free is
// not in the picture yet. Everything is measured on the drawn bodies with the camera of the renderer. A PASS is not an approval of the video.
import type {Cam3, V3} from './math.ts';
import {clamp, deg, dist, dot, segSeg, sub, timeAt, unit, viewOf} from './math.ts';
import type {CamMeta} from './check.ts';
import {freeSoon} from './frame.ts';
import type {ShotLite} from './previs.ts';
import {aspectOf, camOf} from './previs.ts';
import {RIM_LINE, viewAngle} from './rules.ts';
import type {Stage} from './stage.ts';
import {BALL_R, RIM} from './stage.ts';

type View = ReturnType<typeof viewOf>;
const TAU = 2 * Math.PI;
/** ring (10 points) and the upper half of the net (6 points) */
const RING: V3[] = [...Array.from({length: 10}, (_, i): V3 => [RIM[0] + 0.225 * Math.cos((i / 10) * TAU), RIM[1] + 0.225 * Math.sin((i / 10) * TAU), RIM[2]]), ...Array.from({length: 6}, (_, i): V3 => [RIM[0] + 0.17 * Math.cos((i / 6) * TAU), RIM[1] + 0.17 * Math.sin((i / 6) * TAU), RIM[2] - 0.22])];
/** the frame of the board (a band of 7 cm on its edges, 5 cm of pad under it) stands between the lens and a point; the glass does not hide anything */
export const behindBand = (p: V3, cam: V3): boolean => {
  const u = (1.2 - cam[1]) / (p[1] - cam[1]);
  if (!(u > 0 && u < 1)) return false;
  const x = Math.abs(cam[0] + (p[0] - cam[0]) * u), z = cam[2] + (p[2] - cam[2]) * u;
  return x < 0.92 && z > 2.85 && z < 3.97 && (x > 0.83 || z < 2.97 || z > 3.88);
};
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
/** a hand of an opponent that lies on the ball in the picture and is far from it in the hall */
export const falseTouch = (s: Stage, t: number, v: View, fov: number, asp: number): {id: string; m: number} | null => {
  const h = s.holder(t), b = s.ball(t), q = v(b), r = BALL_R / (2 * Math.max(0.2, q.d) * Math.tan((fov * Math.PI) / 360));
  if (!h || q.d < 0.2) return null;
  for (const id of s.ids) if (s.team(id) !== s.team(h)) for (const p of s.body(id, t).hand) { const z = v(p), m = dist(p, b); if (z.d > 0.2 && m > 0.5 && Math.hypot((z.x - q.x) * asp, z.y - q.y) < 1.25 * r + 0.09 / (2 * z.d * Math.tan((fov * Math.PI) / 360))) return {id, m}; }
  return null;
};
const inside = (v: View, P: V3[], m = 0.005) => P.every((p) => { const q = v(p); return q.d > 0.15 && q.x > -m && q.x < 1 + m && q.y > -m && q.y < 1 + m; });

// ---------------------------------------------------------------- the judge
export type Lie = {level: 'FAIL' | 'WARN'; code: 'time-back' | 'direction' | 'basket-side' | 'stacked' | 'basket-hidden' | 'flat-distance' | 'false-touch' | 'free-late' | 'whip' | 'stranger'; shot: number; clip: number; play: number; text: string; value: number};
export type EditCut = {after: number; type?: string; frames?: number; allow?: string[]};
export type EditLite = {fps?: number; cuts?: EditCut[]; /** words on the screen: seconds of the piece */ words?: {t0: number; t1: number; text: string}[]; /** motion blur of the renderer is on */ blur?: boolean};
type Shot = ShotLite & {spec: ShotLite['spec'] & {cam?: CamMeta & {beat?: string}; labels?: {text: string; clip?: [number, number]}[]}};
/** limits, each with the frame of the V2 films it was set on (docs CAMERA.md "Continuity") */
export const LIES = {/** play seconds the clock may step back at a cut */ back: 0.1, /** share of ring and net hidden while the ball goes in */ basket: 0.4, /** share of a distance the picture must show */ gap: 0.5, /** metres from which a distance is an argument */ far: 1.3,
  /** seconds in the picture before he is free */ lead: 0.8, /** degrees per second a camera may turn without motion blur */ turn: 35, /** share of the shot */ column: 0.3};
/** a sign that the viewer sees: a transition that is not a cut, or a word */
const SIGN = /\b(replay|again|once more|rewind|back|one more time)\b/i;

export const checkContinuity = (shots: (Shot | null)[], o: EditLite = {}): Lie[] => {
  const F: Lie[] = [], fps = o.fps ?? 30;
  let at = 0;
  const E: ({x: Shot; at: number; d: number; a: Cam3; b: Cam3; ta: number; tb: number; ids: string[]; allow: Set<string>} | null)[] = [];
  shots.forEach((x, k) => {
    const d = x?.spec.duration ?? 5, cut = (o.cuts ?? []).find((c) => c.after === k);
    if (!x || !x.stage || (x.spec as {still?: string}).still) { E.push(null); at += d - (cut && cut.type !== 'cut' ? (cut.frames ?? 0) / fps : 0); return; }
    const s = x.stage, asp = aspectOf(x.spec), allow = new Set(x.spec.cam?.allow ?? []), role = x.spec.cam?.role, play = (c: number) => clamp(timeAt(x.spec.time, c), 0, s.duration), n = Math.max(3, Math.round(d / 0.1)), start = at;
    const say = (level: Lie['level'], code: Lie['code'], c: number, value: number, text: string) => F.push({level, code, shot: k + 1, clip: +(start + c).toFixed(2), play: +play(c).toFixed(2), text, value: +value.toFixed(2)});
    const need = (t: number) => (x.spec.cam?.essential ?? []).filter((e) => t >= (e.t0 ?? -1) - 1e-3 && t <= (e.t1 ?? 1e9) + 1e-3 && (!e.part || e.part === 'body')).flatMap((e) => e.ids).filter((id, i, L) => L.indexOf(id) === i);
    const col = {n: 0, at: -1, who: [] as string[]}, touch = {n: 0, at: -1, id: '', m: 0}, gap = new Map<string, {n: number; bad: number; at: number; v: number; m: number}>(), late = new Map<string, {n: number; out: number; at: number; t: number}>(), net = {n: 0, h: 0, at: -1};
    const tactical = role === 'tactical' || role === 'wide' || role === undefined, fin = s.flights.filter((f) => f.type !== 'pass' && f.t1 > play(0) && f.t1 < play(d));
    for (let i = 0; i <= n; i++) {
      const c = (i / n) * (d - 1e-3), t = play(c), cam = camOf(x, c), v = viewOf(cam, asp), ids = need(t);
      const g = ids.length > 2 ? column(s, ids, t, v, cam.fov, asp) : [];
      if (g.length > 2) { col.n++; if (col.at < 0) { col.at = c; col.who = g; } }
      const f = falseTouch(s, t, v, cam.fov, asp);
      if (f) { touch.n++; if (touch.at < 0) { touch.at = c; touch.id = f.id; touch.m = f.m; } }
      // a defender who is far away is the lesson of these events: the picture has to show the distance
      for (const e of s.events()) if (['closeout', 'open_shooter'].includes(e.type) && t >= e.t0 && t <= Math.min(e.t1, e.t0 + 1.4)) {
        const [a, b] = e.players, p = s.body(a, t).hips, q = s.body(b, t).hips, m = Math.hypot(p[0] - q[0], p[1] - q[1]);
        if (m < LIES.far || !ids.includes(a) || !ids.includes(b) || !inside(v, [p, q])) continue;
        const key = [a, b].sort().join('-'), w = gap.get(key) ?? {n: 0, bad: 0, at: -1, v: 1, m}, r = readable(p, q, cam);
        w.n++; if (r < LIES.gap) { w.bad++; if (w.at < 0) { w.at = c; w.m = m; } w.v = Math.min(w.v, r); }
        gap.set(key, w);
      }
      if (tactical) for (const z of freeSoon(s, t, LIES.lead)) { const w = late.get(z.id) ?? {n: 0, out: 0, at: -1, t: z.t}; w.n++; if (!inside(v, s.points(z.id, t), 0.01)) { w.out++; if (w.at < 0) w.at = c; } late.set(z.id, w); }
    }
    // the moment of the finish frame by frame: the ball is at the ring
    for (const f of fin) for (let c = 0; c < d; c += 1 / fps) { const t = play(c); if (Math.abs(t - f.t1) > 0.14) continue; const cam = camOf(x, c), h = basketHidden(s, t, cam, viewOf(cam, asp)); net.n++; net.h += h; if (h > LIES.basket && net.at < 0) net.at = c; }
    if (col.n / (n + 1) > LIES.column) say(col.n / (n + 1) > 0.5 ? 'FAIL' : 'WARN', 'stacked', col.at, col.n / (n + 1), `${col.who.join(', ')} stand in one column for ${Math.round((100 * col.n) / (n + 1))} % of the shot: nobody can see who does what (turn the camera 35 to 50 degrees or go up)`);
    if (touch.n > 1 && !allow.has('touch')) say('WARN', 'false-touch', touch.at, touch.m, `the hand of ${touch.id} lies on the ball in the picture and is ${touch.m.toFixed(1)} m away from it`);
    for (const [key, w] of gap) if (w.bad / w.n > 0.5 && w.bad > 1) say(w.v < 0.42 ? 'FAIL' : 'WARN', 'flat-distance', w.at, w.v, `${key.replace('-', ' and ')} are ${w.m.toFixed(1)} m apart, the picture shows ${Math.round(100 * w.v)} % of it (camera on their line: go 40 to 60 degrees to the side)`);
    if (!allow.has('free')) for (const [id, w] of late) if (w.out / w.n > 0.5 && w.out > 1) say('FAIL', 'free-late', w.at, w.out / w.n, `${id} is free at play ${w.t.toFixed(2)} s and is not in the picture for ${Math.round((100 * w.out) / w.n)} % of the ${LIES.lead} s before`);
    if (net.n && net.h / net.n > LIES.basket) say(net.h / net.n > 0.6 ? 'FAIL' : 'WARN', 'basket-hidden', Math.max(0, net.at), net.h / net.n, `${Math.round((100 * net.h) / net.n)} % of ring and net are hidden while the ball goes in`);
    // turning speed of the camera, over a fifth of a second
    let top = 0, topAt = 0;
    const w = Math.max(1, Math.round(0.2 * fps));
    for (let i = w; i < Math.round(d * fps); i++) { const a = camOf(x, (i - w) / fps), b = camOf(x, i / fps), q = viewAngle(a, b) / (w / fps); if (q > top) { top = q; topAt = (i - w / 2) / fps; } }
    if (top > LIES.turn && !o.blur && !allow.has('whip')) say(top > 2 * LIES.turn ? 'FAIL' : 'WARN', 'whip', topAt, top, `the camera turns at ${Math.round(top)} degrees per second without motion blur (at most ${LIES.turn})`);
    E.push({x, at, d, a: camOf(x, 0), b: camOf(x, d - 1 / fps), ta: play(0), tb: play(d - 1 / fps), ids: need(play(d - 1 / fps)), allow});
    at += d - (cut && cut.type !== 'cut' ? (cut.frames ?? 0) / fps : 0);
  });
  for (let k = 0; k + 1 < E.length; k++) {
    const A = E[k], B = E[k + 1], T = (o.cuts ?? []).find((c) => c.after === k);
    if (!A || !B || A.x.stage.play.id !== B.x.stage.play.id) continue;
    const s = B.x.stage, allow = new Set([...B.allow, ...(T?.allow ?? [])]), say = (level: Lie['level'], code: Lie['code'], value: number, text: string) => F.push({level, code, shot: k + 2, clip: +B.at.toFixed(2), play: +B.ta.toFixed(2), text, value: +value.toFixed(2)});
    const words = [...(o.words ?? []), ...(B.x.spec.labels ?? []).map((l) => ({text: l.text, t0: B.at + (l.clip?.[0] ?? 0), t1: B.at + (l.clip?.[1] ?? 9)}))].filter((w) => w.t0 < B.at + 0.7 && w.t1 > B.at + 0.2).map((w) => w.text).join(' ');
    const sign = (!!T?.type && T.type !== 'cut' && T.type !== 'hard') || SIGN.test(words), back = A.tb - B.ta, again = back > LIES.back;
    if (again && !sign && !allow.has('replay')) say(back > 0.25 ? 'FAIL' : 'WARN', 'time-back', back, `time runs ${back.toFixed(2)} s back at this cut and nothing tells the viewer that it is a replay (a transition or the word REPLAY, slower than the first time)`);
    // where the attack goes in the picture: from the ball to the basket, the same ball for both cameras
    const ball = s.ball(B.ta), P = (c: Cam3) => { const v = viewOf(c, aspectOf(B.x.spec)); return RIM_LINE(c, ball, v); }, p = P(A.b), q = P(B.a), swing = Math.abs(deg(Math.atan2(p.dir[0] * q.dir[1] - p.dir[1] * q.dir[0], p.dir[0] * q.dir[0] + p.dir[1] * q.dir[1])));
    const quiet = sign && again;                                      // a marked replay may show the other side
    if (p.dir[0] * q.dir[0] < 0 && Math.min(Math.abs(p.dir[0]), Math.abs(q.dir[0])) > 0.4 && !allow.has('line') && !quiet) say('FAIL', 'direction', swing, `the attack changes its direction on the screen (${p.dir[0] > 0 ? 'right' : 'left'} to ${q.dir[0] > 0 ? 'right' : 'left'})`);
    else if (p.rim && q.rim && (p.rim.x - 0.5) * (q.rim.x - 0.5) < 0 && Math.abs(p.rim.x - q.rim.x) > 0.3 && viewAngle(A.b, B.a) > 45 && !allow.has('line') && !quiet) say('WARN', 'basket-side', Math.abs(p.rim.x - q.rim.x), `the basket jumps from the ${p.rim.x < 0.5 ? 'left' : 'right'} to the ${q.rim.x < 0.5 ? 'left' : 'right'} of the picture while the camera turns ${Math.round(viewAngle(A.b, B.a))} degrees`);
    // identity: somebody of the shot before is in the first picture
    const v = viewOf(B.a, aspectOf(B.x.spec)), ids = A.ids.length ? A.ids : s.holder(A.tb) ? [s.holder(A.tb)!] : [];
    if (ids.length && !again && !ids.some((id) => inside(v, [s.body(id, B.ta).chest])) && !inside(v, [ball])) say('WARN', 'stranger', 0, `nobody of the shot before (${ids.join(', ')}) and no ball in the first picture: who is this?`);
  }
  return F.sort((a, b) => a.clip - b.clip);
};
