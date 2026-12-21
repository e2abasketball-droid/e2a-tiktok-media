// E2A INNOVATION LAB S2 wave 2 "vis3int" - combined overlay budget for Tactical3D shots that carry BOTH shot.vi and shot.vis3.
// Owner rule (Visual Standard v1): max 2 tactical overlays on screen. shot.vi keeps its slots first (it was there before);
// shot.vis3 gets what is left, capped by its own budget, in the order its layers are listed. Pure (tested in vis3int.test.mts).
import type {Play} from '../../tactical/play.ts';
import type {BudgetLayer} from '../vi/analytics2.ts';
import {budgetAt, budgetTrack} from '../vi/analytics2.ts';

export const MAX_OVERLAYS = 2;
export type ViBudgetSpec = {layers: string[]; budget?: number; budgetPriority?: Partial<Record<BudgetLayer, number>>};
/** VI layers live at play time pt: with a VI budget, the budget's picks at pt (same track VI3D uses); else every listed layer */
export const viLiveCount = (play: Play, vi: ViBudgetSpec | undefined, pt: number): number => {
  if (!vi || !vi.layers.length) return 0;
  if (vi.budget === undefined) return vi.layers.length;
  const t = Math.max(0, Math.min(play.duration, pt));
  return budgetAt(budgetTrack(play, vi.layers as BudgetLayer[], vi.budget, vi.budgetPriority ?? {}), t).length;
};
/** vis3 layers allowed at this moment: first N listed, N = min(own budget, MAX_OVERLAYS - live VI layers), never negative */
export const vis3Allowed = <L extends string>(layers: L[], ownBudget: number | undefined, viLive: number, max = MAX_OVERLAYS): L[] => {
  const n = Math.max(0, Math.min(ownBudget ?? max, max - viLive));
  return layers.slice(0, n);
};
