// E2A INNOVATION LAB S2 wave 2 "vis3int" - opt-in screen-space label layout for VIS3D floor labels.
//
// Port of the VI label layout (../vi/labelLayout.ts, Wave C de-overlap + Wave F avoidPlayers) to the vis3 layers: labels are
// clamped into the safe area, then placed in a FIXED order (layer priority from the requested layer order, then key) and
// pushed down the screen just enough to clear the labels already placed and, with avoidPlayers, every player's standing
// body box (bodyRect). The push is a continuous function of positions + camera (no per-frame state, no jumps).
// Pure: no three.js, no React (tested in vis3int.test.mts).
import type {Projector, SafeRect, V2} from '../project3d.ts';
import type {LabelItem, Rect} from '../vi/labelLayout.ts';
import {bodyRect, deoverlapLabels, labelRect, rectOverlap} from '../vi/labelLayout.ts';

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
