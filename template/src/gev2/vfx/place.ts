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
export const placeLabel = (S: Sample[], w: number, h: number, safe: Safe = SAFE): Place => {
  const g = h * 0.5 + 34, s = w / 2 + 44, C: [number, number, 'head' | 'feet', number][] = [[0, -g, 'head', 0], [0, -g - 46, 'head', 0.35], [s * 0.62, -g - 8, 'head', 0.5], [-s * 0.62, -g - 8, 'head', 0.5], [0, -g - 110, 'head', 0.8],
    [s, -g + 26, 'head', 0.8], [-s, -g + 26, 'head', 0.8], [s + 14, 34, 'head', 1.1], [-s - 14, 34, 'head', 1.1], [0, h * 0.5 + 46, 'feet', 1], [s, h * 0.5 + 20, 'feet', 1.3], [-s, h * 0.5 + 20, 'feet', 1.3], [0, h * 0.5 + 110, 'feet', 1.5], [s, -g - 130, 'head', 1.4], [-s, -g - 130, 'head', 1.4], [0, -g - 190, 'head', 1.6], [s + 90, -g - 60, 'head', 1.05], [-s - 90, -g - 60, 'head', 1.05]];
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
