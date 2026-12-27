// MDS v1 — layout safety: boxes, safe zones, overlap with protected subjects (ball, players, rim, faces,
// tactical advantage) and automatic re-placement. Used by titles, sports graphics and the subtitle system.
import {Box, safeBox} from './tokens';

export type Subject = Box & {kind: 'ball' | 'player' | 'face' | 'rim' | 'advantage' | 'logo' | 'text' | 'other'; id?: string; weight?: number};

export const area = (b: Box) => Math.max(0, b.w) * Math.max(0, b.h);
export const inter = (a: Box, b: Box): Box => {
  const x = Math.max(a.x, b.x), y = Math.max(a.y, b.y);
  const x2 = Math.min(a.x + a.w, b.x + b.w), y2 = Math.min(a.y + a.h, b.y + b.h);
  return {x, y, w: Math.max(0, x2 - x), h: Math.max(0, y2 - y)};
};
/** fraction of `b` covered by `a` */
export const covers = (a: Box, b: Box) => (area(b) ? area(inter(a, b)) / area(b) : 0);
export const inflate = (b: Box, m: number): Box => ({x: b.x - m, y: b.y - m, w: b.w + 2 * m, h: b.h + 2 * m});
export const inside = (b: Box, outer: Box, tol = 0) =>
  b.x >= outer.x - tol && b.y >= outer.y - tol && b.x + b.w <= outer.x + outer.w + tol && b.y + b.h <= outer.y + outer.h + tol;

/** Protection margin per subject kind (px at 1080 wide). Ball and faces get the most room. */
const MARGIN: Record<Subject['kind'], number> = {ball: 40, face: 32, player: 12, rim: 24, advantage: 24, logo: 16, text: 12, other: 8};

export type Conflict = {subject: Subject; overlap: number};
export const conflicts = (b: Box, subjects: Subject[], threshold = 0.02): Conflict[] =>
  subjects
    .map((s) => ({subject: s, overlap: covers(b, inflate(s, MARGIN[s.kind]))}))
    .filter((c) => c.overlap > threshold);

/**
 * Pick the first candidate box that stays in the safe zone and clears every protected subject.
 * If none is clean, returns the least bad one plus `clean:false`, and the caller should shrink or drop the element
 * (permanent typography rule: titles never cover players, ball, rim, trajectories or defenders).
 */
export const placeAvoiding = (candidates: Box[], subjects: Subject[], frameW: number, frameH: number) => {
  const safe = safeBox(frameW, frameH);
  let best = {box: candidates[0], score: Infinity, clean: false, index: 0};
  candidates.forEach((c, i) => {
    const out = inside(c, safe) ? 0 : 1;
    const cost = conflicts(c, subjects).reduce((s, x) => s + x.overlap * (x.subject.weight ?? (x.subject.kind === 'ball' ? 4 : x.subject.kind === 'face' ? 3 : 2)), 0);
    const score = cost + out * 5 + i * 0.001;
    if (score < best.score) best = {box: c, score, clean: cost === 0 && out === 0, index: i};
  });
  return best;
};

/** Standard vertical text slots for 9:16 (top band, upper-middle, lower-middle, low subtitle band). */
export const SLOTS_9x16 = (h: number, w = 1080, bandH = 220): Box[] => [
  {x: 80, y: 1260, w: w - 230, h: bandH}, // subtitle band (above IG caption)
  {x: 80, y: 300, w: w - 230, h: bandH}, // top band
  {x: 80, y: 1020, w: w - 230, h: bandH},
  {x: 80, y: 560, w: w - 230, h: bandH},
];
