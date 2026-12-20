// E2A INNOVATION LAB (2026-12-20, Wave C "vi2") - deterministic screen-space DE-OVERLAP of VI floor labels.
//
// Problem: labels are clamped into the safe area one by one (project3d.clampFloorLabel), so two clamped labels can stack
// (RECOVER drawn over LOW MAN). Fix: after the clamp, labels are placed in a FIXED order (priority, then key: never the
// on-screen position, so the order cannot flip between frames) and each later label is pushed DOWN the screen (toward the
// camera) by exactly the amount needed to clear the ones already placed, scaled by smooth ramps on the horizontal and
// vertical overlap depth. The push is therefore a CONTINUOUS function of the player positions and the camera: a label
// slides, it never jumps from one frame to the next (temporal stability without per-frame state, so Remotion can render
// frames in any order). Only if the push would leave the safe area is the label pushed UP instead.
// Pure: no three.js, no React. Tested in labelLayout.test.mts.
import type {Projector, SafeRect, V2} from '../project3d.ts';
import {clampFloorLabel} from '../project3d.ts';

export type LabelItem = {key: string; c: V2; right: V2; up: V2; hw: number; hh: number; z: number; prio: number};
export type Rect = {x0: number; y0: number; x1: number; y1: number};
/** rampX / rampY: overlap depth (px) over which the push grows from 0 to full (default: half the label's own width / height) */
export type LayoutOpts = {margin?: number; rampX?: number; rampY?: number; clamp?: boolean;
  /** Wave F (opt-in): screen rects that are already "placed" before any label (e.g. player bodies from bodyRect), so a label
   *  that overlaps one is pushed down (toward the camera, in front of the feet) by the same continuous rule. Default none =
   *  output identical to before. */
  obstacles?: Rect[]};

/** screen bounding box of a floor label (4 projected corners), or null if a corner is behind the camera */
export const labelRect = (pr: Projector, c: V2, right: V2, up: V2, hw: number, hh: number, z: number): Rect | null => {
  const q = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => pr.project([c[0] + right[0] * hw * a + up[0] * hh * b, c[1] + right[1] * hw * a + up[1] * hh * b, z]));
  if (q.some((p) => !p.visible)) return null;
  return {x0: Math.min(...q.map((p) => p.x)), x1: Math.max(...q.map((p) => p.x)), y0: Math.min(...q.map((p) => p.y)), y1: Math.max(...q.map((p) => p.y))};
};
export const rectOverlap = (a: Rect, b: Rect, m = 0) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) + m) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) + m);
const smooth = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
export const layoutOrder = (items: LabelItem[]) => items.slice().sort((a, b) => b.prio - a.prio || (a.key < b.key ? -1 : a.key > b.key ? 1 : 0));

/** final floor centre of every label (clamped into `safe`, then de-overlapped), keyed by label key */
export const deoverlapLabels = (pr: Projector, items: LabelItem[], safe: SafeRect, o: LayoutOpts = {}): Record<string, V2> => {
  const m = o.margin ?? 8;
  const out: Record<string, V2> = {};
  const placed: Rect[] = (o.obstacles ?? []).slice();
  for (const it of layoutOrder(items)) {
    const c0 = o.clamp === false ? it.c : clampFloorLabel(pr, it.c, it.right, it.up, it.hw, it.hh, it.z, safe);
    const r = labelRect(pr, c0, it.right, it.up, it.hw, it.hh, it.z);
    if (!r) { out[it.key] = c0; continue; }
    const rx = o.rampX ?? Math.max(12, (r.x1 - r.x0) * 0.5), ry = o.rampY ?? Math.max(8, (r.y1 - r.y0) * 0.5);
    // push down: iterate over placed rects in order; each push is need * ramp(x overlap) * ramp(y overlap)
    let dy = 0;
    for (let pass = 0; pass < 2; pass++) for (const p of placed) {
      const cur = {x0: r.x0, x1: r.x1, y0: r.y0 + dy, y1: r.y1 + dy};
      const xo = Math.min(cur.x1, p.x1) - Math.max(cur.x0, p.x0) + m;
      const yo = Math.min(cur.y1, p.y1) - Math.max(cur.y0, p.y0) + m;
      if (xo <= 0 || yo <= 0) continue;
      const need = p.y1 + m - cur.y0;            // shift that puts this label just under p
      dy += Math.max(0, need) * smooth(xo / rx) * smooth(yo / ry);
    }
    if (r.y1 + dy > safe.bottom) {
      // no room below: go above every overlapping placed label instead (rare; only at the bottom edge of the safe area)
      let up = 0;
      for (const p of placed) {
        const xo = Math.min(r.x1, p.x1) - Math.max(r.x0, p.x0) + m;
        if (xo > 0 && p.y0 - m < r.y1 - up && p.y1 + m > r.y0 - up) up = Math.max(up, r.y1 - (p.y0 - m));
      }
      dy = -up;
    }
    const fin = {x0: r.x0, x1: r.x1, y0: r.y0 + dy, y1: r.y1 + dy};
    placed.push(fin);
    if (Math.abs(dy) < 0.25) { out[it.key] = c0; continue; }
    const s = pr.project([c0[0], c0[1], it.z]);
    out[it.key] = pr.unproject(s.x, s.y + dy, it.z) ?? c0;
  }
  return out;
};

/** Wave F: screen bounding box of a standing player (vertical box of half-width hw m and height h m on floor point pos), or
 *  null if behind the camera. Used as a de-overlap obstacle so labels do not sit on a body. */
export const bodyRect = (pr: Projector, pos: V2, h = 1.95, hw = 0.3): Rect | null => {
  const q: ReturnType<Projector['project']>[] = [];
  for (const z of [0, h]) for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) q.push(pr.project([pos[0] + a * hw, pos[1] + b * hw, z]));
  if (q.some((p) => !p.visible)) return null;
  return {x0: Math.min(...q.map((p) => p.x)), x1: Math.max(...q.map((p) => p.x)), y0: Math.min(...q.map((p) => p.y)), y1: Math.max(...q.map((p) => p.y))};
};

/** total pixel overlap between the laid-out labels (QC metric; 0 = no stacking) */
export const totalOverlap = (pr: Projector, items: LabelItem[], centres: Record<string, V2>): number => {
  const rs = items.map((it) => labelRect(pr, centres[it.key] ?? it.c, it.right, it.up, it.hw, it.hh, it.z)).filter((r): r is Rect => !!r);
  let s = 0;
  for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) s += rectOverlap(rs[i], rs[j]);
  return s;
};
