// E2A INNOVATION LAB S2 wave 2 "vis3int" - opt-in screen-space label layout for VIS3D floor labels.
//
// Port of the VI label layout (../vi/labelLayout.ts, Wave C de-overlap + Wave F avoidPlayers) to the vis3 layers: labels are
// clamped into the safe area, then placed in a FIXED order (layer priority from the requested layer order, then key) and
// pushed down the screen just enough to clear the labels already placed and, with avoidPlayers, every player's standing
// body box (bodyRect). The push is a continuous function of positions + camera (no per-frame state, no jumps).
// Pure: no three.js, no React (tested in vis3int.test.mts).
import type {Projector, SafeRect, V2} from '../project3d.ts';
import type {LabelItem, Rect} from '../vi/labelLayout.ts';
import type {LayoutOpts} from '../vi/labelLayout.ts';
import {bodyRect, deoverlapLabels, labelRect, layoutOrder, rectOverlap} from '../vi/labelLayout.ts';
import {clampFloorLabel} from '../project3d.ts';

/** vis3 layer of a VIS3D label key (keys are `<prefix>:...`) */
const PREFIX: Record<string, string> = {sup: 'superiority', mm: 'mismatch', gauge: 'gauge', wedge: 'wedge', cut: 'cut', err: 'error', win: 'window'};
export const labelLayer = (key: string): string | undefined => PREFIX[key.split(':')[0]];
/** label priority: the first requested layer wins (owner order), measured errors always first */
export const vis3LabelPrio = (key: string, layers: string[]): number => {
  const l = labelLayer(key);
  if (l === 'error') return 100;
  const i = l ? layers.indexOf(l) : -1;
  return i < 0 ? 0 : 50 - i;
};
/** screen rects of the players' bodies (obstacles), skipping anyone behind the camera */
export const bodyObstacles = (pr: Projector, pos: V2[]): Rect[] => pos.map((p) => bodyRect(pr, p)).filter((r): r is Rect => !!r);
/** final floor centre of every label (keyed) */
export const layoutVis3Labels = (pr: Projector, items: LabelItem[], safe: SafeRect, o: {bodies?: V2[]} = {}): Record<string, V2> =>
  deoverlapLabels(pr, items, safe, o.bodies ? {obstacles: bodyObstacles(pr, o.bodies)} : {});
/** QC metric: total px overlap of the labels with the body boxes (0 = no label on a body) */
export const labelBodyOverlap = (pr: Projector, items: LabelItem[], centres: Record<string, V2>, bodies: V2[]): number => {
  const bs = bodyObstacles(pr, bodies);
  let s = 0;
  for (const it of items) {
    const r = labelRect(pr, centres[it.key] ?? it.c, it.right, it.up, it.hw, it.hh, it.z);
    if (r) for (const b of bs) s += rectOverlap(r, b);
  }
  return s;
};

// ---------------------------------------------------------------- wave 3 "vis3polish" (opt-in `nearLabels`)
// Defect (wave-2 demo f135): with avoidPlayers, a label with no room BELOW its obstacles took labelLayout's "push up" branch and
// landed ~600 px above its anchor (above every overlapping body). Here, when the continuous push-down would leave the safe area,
// the label first tries the nearest free HORIZONTAL slot (left / right of each overlapping rect, inside the safe area, clear of
// everything already placed), then the nearest free slot above, and keeps the candidate with the smallest screen displacement.
// (wave-3 refinement after the f135 probe: the label was too wide for a pure side slot, so the fallback is a grid search of the
// nearest free slot, where only the upper 60 % of a body is forbidden: a floor label under the shins / feet stays legible.)
// When the push-down fits, the result is exactly the base layout's (same code path). Still a pure function of positions +
// camera (no per-frame state). The candidate choice is discrete: a switch left <-> right can move the label by at most its
// own width + an obstacle width (the base branch jumped by the whole stack height).

/** fraction (from the head down) of a body box that a label must not cover in the near fallback; below it = shins / feet */
export const NEAR_TORSO = 0.6;
/** soft-min temperature (px of cost) of the near fallback */
export const NEAR_TAU = 40;
const sm = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
const hits = (a: Rect, placed: Rect[], m: number) => placed.some((p) => Math.min(a.x1, p.x1) - Math.max(a.x0, p.x0) + m > 0 && Math.min(a.y1, p.y1) - Math.max(a.y0, p.y0) + m > 0);
const shift = (r: Rect, dx: number, dy: number): Rect => ({x0: r.x0 + dx, x1: r.x1 + dx, y0: r.y0 + dy, y1: r.y1 + dy});

/** like vi/labelLayout.deoverlapLabels, but "no room below" -> nearest free side slot, then nearest free slot above */
export const deoverlapNear = (pr: Projector, items: LabelItem[], safe: SafeRect, o: LayoutOpts = {}, torso = NEAR_TORSO): Record<string, V2> => {
  const m = o.margin ?? 8;
  const out: Record<string, V2> = {};
  const placed: Rect[] = (o.obstacles ?? []).slice();
  for (const it of layoutOrder(items)) {
    const c0 = o.clamp === false ? it.c : clampFloorLabel(pr, it.c, it.right, it.up, it.hw, it.hh, it.z, safe);
    const r = labelRect(pr, c0, it.right, it.up, it.hw, it.hh, it.z);
    if (!r) { out[it.key] = c0; continue; }
    const rx = o.rampX ?? Math.max(12, (r.x1 - r.x0) * 0.5), ry = o.rampY ?? Math.max(8, (r.y1 - r.y0) * 0.5);
    let dy = 0, dx = 0;
    for (let pass = 0; pass < 2; pass++) for (const p of placed) {
      const cur = shift(r, 0, dy);
      const xo = Math.min(cur.x1, p.x1) - Math.max(cur.x0, p.x0) + m;
      const yo = Math.min(cur.y1, p.y1) - Math.max(cur.y0, p.y0) + m;
      if (xo <= 0 || yo <= 0) continue;
      dy += Math.max(0, p.y1 + m - cur.y0) * sm(xo / rx) * sm(yo / ry);
    }
    if (r.y1 + dy > safe.bottom) {
      // grid search (8 px) of the cheapest slot inside the safe area, clear of every placed LABEL (hard). Bodies are SOFT:
      // cost = screen displacement + 2 * sqrt(px² over the upper `torso` part of a body) + 0.5 * sqrt(px² over whole bodies).
      // A floor label under the shins / feet reads (legs stand on it), a torso over the text does not. Soft costs keep the
      // choice close to continuous: a label slides off a moving torso instead of flipping 600 px when one pixel collides.
      const nObs = (o.obstacles ?? []).length;
      const bodies = placed.slice(0, nObs), labs = placed.slice(nObs);
      const torsos = bodies.map((p) => ({...p, y1: p.y0 + (p.y1 - p.y0) * torso}));
      // soft-min over the candidates (temperature NEAR_TAU px): when two slots cost about the same (a player walking across the
      // label: left vs right), the label slides between them instead of flipping in one frame
      const cs: [number, number, number][] = [];
      let cmin = Infinity;
      const yMin = safe.top - r.y0, yMax = safe.bottom - r.y1, xMin = safe.left - r.x0, xMax = safe.right - r.x1;
      for (let cy = Math.ceil(yMin / 8) * 8; cy <= yMax + 1e-9; cy += 8) for (let cx = Math.ceil(xMin / 8) * 8; cx <= xMax + 1e-9; cx += 8) {
        const d = Math.hypot(cx, cy);
        if (d - cmin > 6 * NEAR_TAU) continue;
        const q = shift(r, cx, cy);
        if (hits(q, labs, m - 0.5)) continue;
        let ovT = 0, ovB = 0;
        for (const p of torsos) ovT += rectOverlap(q, p, m);
        for (const p of bodies) ovB += rectOverlap(q, p);
        // + a small fixed lean to the left (0.2 px per px of x) breaks the exact left/right tie of a body centred on the label,
        //   so the blend does not average two free slots into the torso between them
        const cost = d + 2 * Math.sqrt(ovT) + 0.5 * Math.sqrt(ovB) + 0.2 * cx;
        cs.push([cx, cy, cost]);
        cmin = Math.min(cmin, cost);
      }
      let best: [number, number] | null = null;
      if (cs.length) {
        let sw = 0, sx = 0, sy = 0;
        for (const [cx, cy, c] of cs) { if (c - cmin > 6 * NEAR_TAU) continue; const w = Math.exp(-(c - cmin) / NEAR_TAU); sw += w; sx += w * cx; sy += w * cy; }
        best = [sx / sw, Math.min(yMax, sy / sw)];
      }
      if (best) { dx = best[0]; dy = best[1]; }
      else {
        // nothing free: the base rule (above every overlapping placed rect)
        let up = 0;
        for (const p of placed) {
          const xo = Math.min(r.x1, p.x1) - Math.max(r.x0, p.x0) + m;
          if (xo > 0 && p.y0 - m < r.y1 - up && p.y1 + m > r.y0 - up) up = Math.max(up, r.y1 - (p.y0 - m));
        }
        dy = -up;
      }
    }
    placed.push(shift(r, dx, dy));
    if (Math.abs(dy) < 0.25 && Math.abs(dx) < 0.25) { out[it.key] = c0; continue; }
    const s = pr.project([c0[0], c0[1], it.z]);
    out[it.key] = pr.unproject(s.x + dx, s.y + dy, it.z) ?? c0;
  }
  return out;
};
/** layoutVis3Labels with the near-anchor fallback (opt-in `nearLabels`) */
export const layoutVis3LabelsNear = (pr: Projector, items: LabelItem[], safe: SafeRect, o: {bodies?: V2[]} = {}): Record<string, V2> =>
  deoverlapNear(pr, items, safe, o.bodies ? {obstacles: bodyObstacles(pr, o.bodies)} : {});
/** QC metric: screen distance (px) between the label centre and its anchor's projected centre (with `safe`: the anchor
 *  clamped into the safe area first, i.e. the displacement caused by the layout alone) */
export const labelDisplacement = (pr: Projector, it: LabelItem, c: V2, safe?: SafeRect): number => {
  const c0 = safe ? clampFloorLabel(pr, it.c, it.right, it.up, it.hw, it.hh, it.z, safe) : it.c;
  const a = pr.project([c0[0], c0[1], it.z]), b = pr.project([c[0], c[1], it.z]);
  return Math.hypot(b.x - a.x, b.y - a.y);
};
/** QC metric: px² of the labels over the upper `torso` part of the bodies (0 = no text under a torso / head) */
export const labelTorsoOverlap = (pr: Projector, items: LabelItem[], centres: Record<string, V2>, bodies: V2[], torso = NEAR_TORSO): number => {
  const bs = bodyObstacles(pr, bodies).map((p) => ({...p, y1: p.y0 + (p.y1 - p.y0) * torso}));
  let s = 0;
  for (const it of items) {
    const r = labelRect(pr, centres[it.key] ?? it.c, it.right, it.up, it.hw, it.hh, it.z);
    if (r) for (const b of bs) s += rectOverlap(r, b);
  }
  return s;
};
