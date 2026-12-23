// E2A Graphics Engine V2, cameras: words, pass arcs and subtitles over the simple figures of a previs, so that a draft can be judged before anything is
// rendered. The place of a word follows the rule of the label layer (vfx/labels.ts, vfx/place.ts) with figures instead of drawn heads: a preview, a few px off.
import {placeLabel, SAFE} from '../vfx/place.ts';
import type {Place, Sample} from '../vfx/place.ts';
import type {V3} from './math.ts';
import {clamp, timeAt, viewOf} from './math.ts';
import {aspectOf, camOf} from './previs.ts';
import type {ShotLite} from './previs.ts';

type Cue = {t0: number; t1: number; text: string};
export type Over = {words: {text: string; x: number; y: number; w: number; h: number; role: string}[]; arcs: {p: ([number, number] | null)[]; taken: boolean; k: number}[]; /** rings around feet, on the floor */ rings: {p: ([number, number] | null)[]; role: string}[]; cue?: string};
const FACE = 0.1, ABOVE = 0.15, GLYPH = 0.52;          // m over the joint of the head, m over the middle of the face, width of an Anton letter in heights
const ease = (u: number) => 1 - (1 - clamp(u, 0, 1)) ** 3;

/** share of the frame, 0..1 */
export const overOf = (x: ShotLite): ((clip: number) => Over) => {
  const S = x.spec as any, st = x.stage, asp = aspectOf(S), W = 1080, H = W / asp, safe = {...SAFE, y0: (SAFE.y0 * H) / 1920, y1: (SAFE.y1 * H) / 1920};
  const at = (c: number) => { const t = clamp(timeAt(S.time, c), 0, st.duration), cam = camOf(x, c), v = viewOf(cam, asp), f = Math.tan((cam.fov * Math.PI) / 360); return {t, f, P: (p: V3) => { const q = v(p); return {x: q.x * W, y: q.y * H, d: q.d}; }}; };
  const face = (id: string, t: number, up = 0): V3 => { const h = st.body(id, t).head; return [h[0], h[1], h[2] + FACE + up]; };
  const foot = (on: any, t: number): V3 => { if (Array.isArray(on)) return [on[0], on[1], 0]; if (on === 'ball') { const b = st.ball(t); return [b[0], b[1], 0]; } const b = st.body(on, t); return [(b.an[0][0] + b.an[1][0]) / 2, (b.an[0][1] + b.an[1][1]) / 2, 0]; };
  const tip = (on: any, t: number): V3 => { if (typeof on === 'string' && on !== 'ball') return face(on, t, ABOVE); const f = foot(on, t); return [f[0], f[1], 0.4]; };
  const done: {it: any; pl: Place; w: number; h: number}[] = [];
  for (const it of (S.labels ?? []) as any[]) {
    const [a, b] = it.clip ?? [0, S.duration ?? 5], h = Math.max(34, it.px ?? 48), w = it.text.length * GLYPH * h, L: Sample[] = [];
    for (let i = 0; i < 7; i++) {
      const c = a + ((b - a) * (i + 0.5)) / 7, {t, f, P} = at(c), avoid = [], soft = [], r = (m: number, d: number) => (m / (d * f)) * (H / 2);
      for (const id of st.ids) {
        const A = face(id, t), q = P(A);
        if (q.d > 0) avoid.push({x: q.x, y: q.y, r: r(0.15, q.d) + 6});
        if (id !== it.on) { const B = st.body(id, t).hips; for (const u of [0.35, 0.8, 1.25]) { const s = P([A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u]); if (s.d > 0) soft.push({x: s.x, y: s.y, r: r(0.24, s.d)}); } }
      }
      const q = P(st.ball(t)), F = P(foot(it.on, t)), T = P(tip(it.on, t));
      avoid.push({x: q.x, y: q.y, r: r(0.125, q.d) + 6});
      const taken = done.filter((o) => c >= o.it.clip[0] && c <= o.it.clip[1]).map((o) => { const s = P(o.pl.at === 'head' ? tip(o.it.on, t) : foot(o.it.on, t)); return [s.x + o.pl.dx - o.w / 2 - 12, s.y + o.pl.dy - o.h / 2 - 15, s.x + o.pl.dx + o.w / 2 + 12, s.y + o.pl.dy + o.h / 2 + 15]; });
      L.push({x: T.x, y: T.y, fx: F.x, fy: F.y, avoid, soft, taken});
    }
    done.push({it: {...it, clip: [a, b]}, w, h, pl: it.kind === 'floor' || it.dx !== undefined || it.dy !== undefined ? {dx: it.kind === 'floor' ? 0 : it.dx ?? 0, dy: it.kind === 'floor' ? 0 : it.dy ?? 0, at: it.kind === 'floor' ? 'feet' : it.at ?? 'head', cost: 0, hits: 0, out: 0} : placeLabel(L, w + 10, h + 26, safe)});
  }
  const arcs = ((S.fx ?? []) as any[]).filter((q) => q.fx === 'passArc'), marks = ((S.floor ?? []) as any[]).filter((q) => q.painter === 'playerRing' || q.painter === 'decisionTree');
  return (c) => {
    const {t, P} = at(c), spot = (v: any, z: number): V3 => { if (v === 'rim') return [0, 1.575, 3.05]; const f = foot(v, t); return [f[0], f[1], Array.isArray(v) ? v[2] ?? z : z]; };
    const circle = (on: any, r: number, role: string) => { const f = foot(on, t); return {role, p: Array.from({length: 33}, (_, i) => { const u = (i / 32) * 2 * Math.PI, z = P([f[0] + r * Math.cos(u), f[1] + r * Math.sin(u), 0]); return z.d > 0.25 ? [z.x / W, z.y / H] as [number, number] : null; })}; };
    return {
      rings: marks.filter((q) => c >= (q.clip?.[0] ?? 0) && c <= (q.clip?.[1] ?? 1e9)).flatMap((q) => (q.painter === 'playerRing' ? (q.args.ids ?? []).map((id: string) => circle(id, 0.62, 'attack')) : [circle(q.args.from, 0.62, 'attack'), ...q.args.options.flatMap((o: any, i: number) => (o.to === 'rim' ? [] : [circle(o.to, 0.5, i === q.args.taken ? 'attack' : 'space')]))])),
      words: done.filter((o) => c >= o.it.clip[0] && c <= o.it.clip[1]).map((o) => { const s = P(o.pl.at === 'head' ? tip(o.it.on, t) : foot(o.it.on, t)); return {text: o.it.text, x: (s.x + o.pl.dx) / W, y: (s.y + o.pl.dy) / H, w: o.w / W, h: o.h / H, role: o.it.role ?? 'attack'}; }),
      arcs: arcs.filter((q) => c > (q.clip?.[0] ?? 0) + (q.args.delay ?? 0) && c < (q.clip?.[1] ?? 1e9)).map((q) => {
        const g = q.args, s = c - (q.clip?.[0] ?? 0), p = spot(g.from, 1.5), e = spot(g.to, g.z1 ?? 1.7), top = Math.max(p[2], e[2]) + (g.peak ?? 0.9 + 0.12 * Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2])), m: V3 = [(p[0] + e[0]) / 2, (p[1] + e[1]) / 2, top], on = ease((s - (g.delay ?? 0)) / 0.42), lock = g.lock === undefined || s > g.lock + 0.15;
        return {taken: !!g.taken && lock, k: g.taken || !lock ? 1 : 0.22, p: Array.from({length: 25}, (_, i) => { const u = (i / 24) * on, z = P([0, 1, 2].map((j) => (1 - u) ** 2 * p[j] + 2 * u * (1 - u) * m[j] + u * u * e[j]) as V3); return z.d > 0.25 ? [z.x / W, z.y / H] as [number, number] : null; })};
      }),
    };
  };
};
export const cueAt = (cues: Cue[], t: number) => cues.find((q) => t >= q.t0 && t <= q.t1)?.text;
/** box of a subtitle in shares of the frame (edit/subtitles: Inter 46 px, line 62 px, centre at 73.75 % of the height) */
export const cueBox = (text: string) => { const L = text.split('\n'); return {x: 0.5, y: 0.7375, w: 0.0224 * Math.max(...L.map((l) => l.length)), h: 0.032 * L.length}; };
/** players whose face is under a subtitle at a clip second */
export const facesUnder = (x: ShotLite, clip: number, text: string): string[] => {
  const cam = camOf(x, clip), asp = aspectOf(x.spec), v = viewOf(cam, asp), f = Math.tan((cam.fov * Math.PI) / 360), t = clamp(timeAt(x.spec.time, clip), 0, x.stage.duration), B = cueBox(text);
  return x.stage.ids.filter((id) => { const h = x.stage.body(id, t).head, q = v([h[0], h[1], h[2] + FACE]), r = 0.12 / (2 * f * Math.max(0.3, q.d)); return q.d > 0.3 && Math.abs(q.x - B.x) < B.w / 2 + (0.5 * r) / asp && Math.abs(q.y - B.y) < B.h / 2 + 0.5 * r; });
};
