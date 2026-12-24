// E2A Graphics Engine V2, tactical effects: where a word may stand. Pure (px of a 1080 wide frame), used by the label layer and by the tests:
// inside the safe area, never over a face or the ball, not over another word. One place for the whole life of the word: it never jumps.
export type Circle = {x: number; y: number; r: number};
export type Sample = {/** top of the head on screen */ x: number; y: number; /** feet */ fx: number; fy: number; /** faces and ball to keep free */ avoid: Circle[]; /** bodies of the others: a word on somebody's shirt looks like his name */ soft?: Circle[]; /** taken by other words: x0, y0, x1, y1 */ taken?: number[][]};
export type Safe = {x0: number; y0: number; x1: number; y1: number};
/** 1080 x 1920: titles above, subtitles and app buttons below */
export const SAFE: Safe = {x0: 56, y0: 250, x1: 1024, y1: 1500};
export type Place = {dx: number; dy: number; at: 'head' | 'feet'; cost: number; hits: number; out: number};
const hit = (x: number, y: number, w: number, h: number, c: Circle) => { const dx = Math.max(0, Math.abs(x - c.x) - w / 2), dy = Math.max(0, Math.abs(y - c.y) - h / 2); return Math.max(0, 1 - Math.hypot(dx, dy) / Math.max(1, c.r)); };

/** w, h = size of the word in px; S = the same moment list for every candidate */
/** u (opt-in, default 1): scale of the fixed gaps, for small words of a 16:9 lesson (E2A Learn pins) */
export const placeLabel = (S: Sample[], w: number, h: number, safe: Safe = SAFE, u = 1): Place => {
  const g = h * 0.5 + 34 * u, s = w / 2 + 44 * u, C: [number, number, 'head' | 'feet', number][] = [[0, -g, 'head', 0], [0, -g - 46 * u, 'head', 0.35], [s * 0.62, -g - 8, 'head', 0.5], [-s * 0.62, -g - 8, 'head', 0.5], [0, -g - 110 * u, 'head', 0.8],
    [s, -g + 26 * u, 'head', 0.8], [-s, -g + 26 * u, 'head', 0.8], [s + 14 * u, 34 * u, 'head', 1.1], [-s - 14 * u, 34 * u, 'head', 1.1], [0, h * 0.5 + 46 * u, 'feet', 1], [s, h * 0.5 + 20 * u, 'feet', 1.3], [-s, h * 0.5 + 20 * u, 'feet', 1.3], [0, h * 0.5 + 110 * u, 'feet', 1.5], [s, -g - 130 * u, 'head', 1.4], [-s, -g - 130 * u, 'head', 1.4], [0, -g - 190 * u, 'head', 1.6], [s + 90 * u, -g - 60 * u, 'head', 1.05], [-s - 90 * u, -g - 60 * u, 'head', 1.05]];
  let best: Place | null = null;
  for (const [dx, dy, at, base] of C) {
    let c = base, hits = 0, out = 0;
    for (const q of S) {
      const x = (at === 'head' ? q.x : q.fx) + dx, y = (at === 'head' ? q.y : q.fy) + dy;
      for (const a of q.avoid) { const v = hit(x, y, w, h, a); if (v > 0) { hits++; c += (6 + 10 * v) / S.length; } }
      let b = 0;
      for (const a of q.soft ?? []) b = Math.max(b, hit(x, y, w, h, a));
      if (b > 0) c += (0.5 + 1.1 * b) / S.length;
      const o = Math.max(0, safe.x0 - (x - w / 2)) + Math.max(0, x + w / 2 - safe.x1) + Math.max(0, safe.y0 - (y - h / 2)) + Math.max(0, y + h / 2 - safe.y1);
      if (o > 0) { out = Math.max(out, o); c += (3 + o / 18) / S.length; }
      for (const t of q.taken ?? []) if (x + w / 2 > t[0] && x - w / 2 < t[2] && y + h / 2 > t[1] && y - h / 2 < t[3]) c += 9 / S.length;
    }
    if (!best || c < best.cost - 1e-9) best = {dx, dy, at, cost: c, hits, out};
  }
  return best!;
};

// ---------------------------------------------------------------- the same question on the floor, in metres (frozen pictures: bodies and nodes stand still)
type P2 = [number, number];
const off = (p: P2, l: P2[]) => { let m = Infinity; for (let i = 1; i < l.length; i++) { const a = l[i - 1], b = l[i], x = b[0] - a[0], y = b[1] - a[1], u = Math.max(0, Math.min(1, ((p[0] - a[0]) * x + (p[1] - a[1]) * y) / (x * x + y * y || 1e-9))); m = Math.min(m, Math.hypot(p[0] - a[0] - x * u, p[1] - a[1] - y * u)); } return m; };
/** quiet spot for a number of radius r beside p: the direction with the most room to bodies, lines and other numbers, near before far, inside the half court */
export const quietSpot = (p: P2, r: number, bodies: P2[], lines: P2[][] = [], taken: P2[] = [], near = 0.8): P2 => {
  let best: P2 = p, top = -Infinity;
  for (const d of [near, near + 0.3, near + 0.6]) for (let i = 0; i < 16; i++) {
    const q: P2 = [p[0] + d * Math.cos((i * Math.PI) / 8), p[1] + d * Math.sin((i * Math.PI) / 8)];
    const room = Math.min(...bodies.map((b) => Math.hypot(b[0] - q[0], b[1] - q[1]) - 0.42 - r), ...taken.map((b) => Math.hypot(b[0] - q[0], b[1] - q[1]) - 2.2 * r), ...lines.map((l) => off(q, l) - r - 0.06), 0.3);
    const v = room - 0.1 * d - 4 * (Math.max(0, Math.abs(q[0]) - 7.3) + Math.max(0, 0.3 - q[1]));
    if (v > top + 1e-9) { top = v; best = q; }
  }
  return best;
};
export type Spot = {at: P2; align: CanvasTextAlign; box: number[]};
/** one place per word beside its numbered node (cap height `size`, metres): right, left, below, above, the first that touches no node, no other word and few lines.
 *  rt / dn = right and lower edge of the picture on the floor. bodies: who stands there hides about two metres of floor behind him. across: where a floor point
 *  stands in the picture (-1 .. 1), a word stays inside. Boxes: [x0, y0, x1, y1] along rt and dn */
export const wordSpots = (nodes: P2[], words: (string | undefined)[], size: number, rt: P2, dn: P2, r = 0.36, bodies: P2[] = [], across: (p: P2) => number = () => 0): (Spot | null)[] => {
  const on = (p: P2): P2 => [p[0] * rt[0] + p[1] * rt[1], p[0] * dn[0] + p[1] * dn[1]], U = nodes.map(on), shade = bodies.map(on).map(([x, y]) => [x - 0.35, y - 2.2, x + 0.35, y + 0.15]), done: number[][] = [], h = size * 1.25, g = r + 0.14;
  const over = (a: number[], b: number[]) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  return U.map((p, i) => {
    const t = words[i];
    if (!t) return null;
    const w = size * (0.56 * t.length + 0.1), v = h / 2 + r * 0.95 + 0.06, C: [number, number, CanvasTextAlign][] = [[g, 0, 'left'], [-g, 0, 'right'], [0, v, 'center'], [0, -v, 'center'], [r * 0.8, v * 0.86, 'left'], [-r * 0.8, v * 0.86, 'right'], [r * 0.8, -v * 0.86, 'left'], [-r * 0.8, -v * 0.86, 'right'], [g + 0.5, 0, 'left'], [-g - 0.5, 0, 'right'], [0, v + 0.55, 'center'], [0, -v - 0.55, 'center']];
    let best: Spot | null = null, low = Infinity;
    C.forEach(([x, y, align], k) => {
      const a = p[0] + x, x0 = align === 'left' ? a : align === 'right' ? a - w : a - w / 2, box = [x0, p[1] + y - h / 2, x0 + w, p[1] + y + h / 2];
      let c = 0.015 * k;
      for (const b of done) c += 10 * over(box, b);
      for (const q of [box[0], box[2]]) c += 30 * Math.max(0, Math.abs(across([rt[0] * q + dn[0] * (p[1] + y), rt[1] * q + dn[1] * (p[1] + y)])) - 0.9);
      for (const b of shade) c += 1.6 * over(box, b);
      U.forEach((q) => { c += 12 * over(box, [q[0] - r, q[1] - r, q[0] + r, q[1] + r]); });
      for (let j = 1; j < U.length; j++) for (let s = 1; s < 12; s++) { const l = [U[j - 1][0] + ((U[j][0] - U[j - 1][0]) * s) / 12, U[j - 1][1] + ((U[j][1] - U[j - 1][1]) * s) / 12]; if (l[0] > box[0] && l[0] < box[2] && l[1] > box[1] && l[1] < box[3]) c += 0.12; }
      if (c < low - 1e-9) { low = c; const m: P2 = [rt[0] * a + dn[0] * (p[1] + y), rt[1] * a + dn[1] * (p[1] + y)]; best = {at: m, align, box}; }
    });
    done.push(best!.box);
    return best;
  });
};
