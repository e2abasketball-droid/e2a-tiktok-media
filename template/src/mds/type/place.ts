// MDS v1 · type — placement with protected subjects.
// Rule: text never covers ball, players, rim, faces or the tactical advantage.
// Order of fallbacks: 1) first clean candidate slot at full size, 2) shrink the slot (85 %, 70 %) around its centre,
// 3) render nothing (hidden:true). The caller must treat `hidden` as "drop the text": it is never forced on top.
import {useVideoConfig} from 'remotion';
import {Box, safeBox} from '../core/tokens';
import {Subject, conflicts, inside} from '../core/layout';

export type Placement = {box: Box; scale: number; hidden: boolean; index: number; rejected: Box[]};

const shrink = (b: Box, s: number): Box => ({x: b.x + (b.w * (1 - s)) / 2, y: b.y + (b.h * (1 - s)) / 2, w: b.w * s, h: b.h * s});

export const placeText = (candidates: Box[], subjects: Subject[] = [], frameW: number, frameH: number, respectSafe = true, scales = [1, 0.85, 0.7]): Placement => {
  const safe = safeBox(frameW, frameH);
  const rejected: Box[] = [];
  for (const s of scales) {
    for (let i = 0; i < candidates.length; i++) {
      const b = shrink(candidates[i], s);
      const ok = conflicts(b, subjects).length === 0 && (!respectSafe || inside(b, safe, 1));
      if (ok) return {box: b, scale: s, hidden: false, index: i, rejected};
      if (s === 1) rejected.push(b);
    }
  }
  return {box: candidates[0], scale: 0, hidden: true, index: -1, rejected};
};

/** Resolve the box of a type component from its props (box > slots > fallback). */
export const usePlacement = (p: {box?: Box; slots?: Box[]; subjects?: Subject[]; respectSafe?: boolean}, fallback: Box): Placement => {
  const {width, height} = useVideoConfig();
  const cands = p.box ? [p.box] : p.slots && p.slots.length ? p.slots : [fallback];
  if (!p.subjects || p.subjects.length === 0) return {box: cands[0], scale: 1, hidden: false, index: 0, rejected: []};
  return placeText(cands, p.subjects, width, height, p.respectSafe ?? true);
};

/** Default title box per format: upper-middle band inside the safe zone. */
export const defaultBox = (w: number, h: number, band: 'top' | 'upper' | 'middle' | 'lower' = 'upper', bandH = 360): Box => {
  const s = safeBox(w, h);
  const y = band === 'top' ? s.y + 40 : band === 'upper' ? s.y + s.h * 0.18 : band === 'middle' ? s.y + (s.h - bandH) / 2 : s.y + s.h - bandH - 40;
  return {x: s.x + 16, y: Math.round(y), w: s.w - 32, h: bandH};
};
